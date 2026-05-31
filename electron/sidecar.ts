import { spawn, ChildProcess } from 'child_process'
import http from 'http'
import net from 'net'
import path from 'path'
import { app } from 'electron'
import {
  BackendPortState,
  findBackendPort,
} from './backendPort'

let pythonProcess: ChildProcess | null = null

const BACKEND_DIR = app.isPackaged
  ? path.join(process.resourcesPath, 'backend')
  : path.join(__dirname, '..', 'backend')

function readHealthState(port: number): Promise<BackendPortState | null> {
  return new Promise((resolve) => {
    const req = http.get(`http://127.0.0.1:${port}/health`, { timeout: 500 }, (res) => {
      let body = ''
      res.setEncoding('utf8')
      res.on('data', (chunk) => {
        body += chunk
      })
      res.on('end', () => {
        try {
          const health = JSON.parse(body) as { service?: string }
          resolve(res.statusCode === 200 && health.service === 'petpal'
            ? 'petpal'
            : 'occupied')
        } catch {
          resolve('occupied')
        }
      })
    })
    req.on('error', () => resolve(null))
    req.on('timeout', () => {
      req.destroy()
      resolve(null)
    })
  })
}

function canListen(port: number): Promise<boolean> {
  return new Promise((resolve) => {
    const server = net.createServer()
    server.once('error', () => resolve(false))
    server.once('listening', () => {
      server.close(() => resolve(true))
    })
    server.listen(port, '127.0.0.1')
  })
}

async function probeBackendPort(port: number): Promise<BackendPortState> {
  const healthState = await readHealthState(port)
  if (healthState) return healthState
  return await canListen(port) ? 'available' : 'occupied'
}

export async function startSidecar(): Promise<number> {
  const selection = await findBackendPort(probeBackendPort)
  if (selection.reuseExisting) {
    console.log(`[Python] Reusing PetPal backend on port ${selection.port}`)
    return selection.port
  }
  const port = selection.port

  await new Promise<void>((resolve, reject) => {
    const pythonCmd = process.platform === 'win32' ? 'python' : 'python3'

    const spawnedProcess = spawn(pythonCmd, [
      '-m', 'uvicorn',
      'main:app',
      '--host', '127.0.0.1',
      '--port', String(port),
    ], {
      cwd: BACKEND_DIR,
      stdio: ['pipe', 'pipe', 'pipe'],
      env: {
        ...process.env,
        BACKEND_PORT: String(port),
        PYTHONUNBUFFERED: '1',
      },
    })
    pythonProcess = spawnedProcess

    let started = false
    let startupTimer: ReturnType<typeof setTimeout> | null = null

    const clearStartupTimer = () => {
      if (startupTimer) {
        clearTimeout(startupTimer)
        startupTimer = null
      }
    }

    const markStarted = () => {
      if (started) return
      started = true
      clearStartupTimer()
      resolve()
    }

    const failStartup = (error: Error) => {
      if (started) return
      started = true
      clearStartupTimer()
      reject(error)
    }

    spawnedProcess.stdout?.on('data', (data: Buffer) => {
      const msg = data.toString().trim()
      console.log(`[Python] ${msg}`)

      // Detect when uvicorn is ready
      if (msg.includes('Uvicorn running') && !started) {
        markStarted()
      }
    })

    spawnedProcess.stderr?.on('data', (data: Buffer) => {
      const msg = data.toString().trim()
      console.error(`[Python ERR] ${msg}`)

      // uvicorn logs startup info to stderr
      if (msg.includes('Uvicorn running') && !started) {
        markStarted()
      }
    })

    spawnedProcess.on('error', (err) => {
      console.error('[Python] Failed to start:', err.message)
      if (!started) {
        failStartup(err)
      }
    })

    spawnedProcess.on('exit', (code, signal) => {
      console.log(`[Python] Exited with code ${code}, signal ${signal}`)
      if (pythonProcess === spawnedProcess) {
        pythonProcess = null
      }
      if (!started) {
        failStartup(new Error(`PetPal backend exited before startup with code ${code}`))
      }
    })

    startupTimer = setTimeout(() => {
      if (!started) {
        const timedOutProcess = spawnedProcess
        failStartup(new Error('PetPal backend startup timed out'))
        timedOutProcess?.kill('SIGTERM')
      }
    }, 60000)
  })

  return port
}

export function stopSidecar(): void {
  if (pythonProcess) {
    const processToStop = pythonProcess
    console.log('[Python] Stopping sidecar...')
    processToStop.kill('SIGTERM')

    // Force kill after 5s if not terminated
    setTimeout(() => {
      if (pythonProcess === processToStop && processToStop.exitCode === null) {
        console.warn('[Python] Force killing sidecar')
        processToStop.kill('SIGKILL')
        pythonProcess = null
      }
    }, 5000)
  }
}

export function isSidecarRunning(): boolean {
  return pythonProcess !== null && pythonProcess.exitCode === null
}
