import { app, BrowserWindow, dialog, screen } from 'electron'
import path from 'path'
import { setupTray } from './tray'
import { registerIpcHandlers } from './ipc'
import { startSidecar, stopSidecar } from './sidecar'

let mainWindow: BrowserWindow | null = null

async function createWindow() {
  const { width: screenWidth, height: screenHeight } = screen.getPrimaryDisplay().workAreaSize

  mainWindow = new BrowserWindow({
    width: screenWidth,
    height: screenHeight,
    x: 0,
    y: 0,
    transparent: true,
    frame: false,
    alwaysOnTop: false,
    resizable: false,
    skipTaskbar: true,
    hasShadow: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
    },
  })

  // Click-through: make the window transparent to mouse events
  // except where pet sprites are rendered
  mainWindow.setIgnoreMouseEvents(true, { forward: true })

  // Load the app
  if (process.env.VITE_DEV_SERVER_URL) {
    await mainWindow.loadURL(process.env.VITE_DEV_SERVER_URL)
    if (process.env.PETPAL_OPEN_DEVTOOLS === '1') {
      mainWindow.webContents.openDevTools({ mode: 'detach' })
    }
  } else {
    await mainWindow.loadFile(path.join(__dirname, '../dist/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })

  return mainWindow
}

app.whenReady().then(async () => {
  // Start Python sidecar
  const backendPort = await startSidecar()
  process.env.PETPAL_BACKEND_PORT = String(backendPort)

  // Register IPC handlers
  registerIpcHandlers()

  // Create main window
  await createWindow()

  // Setup system tray
  setupTray(() => mainWindow)

  app.on('activate', async () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      await createWindow()
    }
  })
}).catch((error: unknown) => {
  const message = error instanceof Error ? error.message : String(error)
  console.error('[PetPal] Failed to start:', error)
  dialog.showErrorBox('PetPal 启动失败', message)
  app.quit()
})

app.on('window-all-closed', () => {
  stopSidecar()
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

app.on('before-quit', () => {
  stopSidecar()
})

export { mainWindow }
