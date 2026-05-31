import { contextBridge, ipcRenderer } from 'electron'
import { buildBackendUrl, parseBackendPort } from './backendPort'

const backendPort = parseBackendPort(process.env.PETPAL_BACKEND_PORT)

// Expose protected APIs to the renderer process
contextBridge.exposeInMainWorld('electronAPI', {
  // Window controls
  minimizeWindow: () => ipcRenderer.invoke('window:minimize'),
  closeWindow: () => ipcRenderer.invoke('window:close'),

  // Mouse event control
  setIgnoreMouseEvents: (ignore: boolean) =>
    ipcRenderer.send('window:setIgnoreMouseEvents', ignore),

  // Window positioning
  setWindowPosition: (x: number, y: number) =>
    ipcRenderer.invoke('window:setPosition', x, y),
  getWindowBounds: () => ipcRenderer.invoke('window:getBounds'),
  getActiveWindowBounds: () => ipcRenderer.invoke('desktop:getActiveWindowBounds'),

  // Backend configuration
  getBackendUrl: () => buildBackendUrl(backendPort),

  // Main-process navigation requests
  onOpenSettings: (callback: () => void) => {
    const handler = () => callback()
    ipcRenderer.on('settings:open', handler)
    return () => ipcRenderer.removeListener('settings:open', handler)
  },
})

// Type definitions for the renderer
declare global {
  interface Window {
    electronAPI: {
      minimizeWindow: () => Promise<void>
      closeWindow: () => Promise<void>
      setIgnoreMouseEvents: (ignore: boolean) => void
      setWindowPosition: (x: number, y: number) => Promise<void>
      getWindowBounds: () => Promise<Electron.Rectangle>
      getActiveWindowBounds: () => Promise<Electron.Rectangle | null>
      getBackendUrl: () => string
      onOpenSettings: (callback: () => void) => () => void
    }
  }
}
