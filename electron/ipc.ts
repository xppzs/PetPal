import { BrowserWindow, ipcMain } from 'electron'
import { getActiveWindowBounds } from './activeWindow'

export function registerIpcHandlers() {
  // Window controls
  ipcMain.handle('window:minimize', (event) => {
    const win = BrowserWindow.fromWebContents(event.sender)
    win?.minimize()
  })

  ipcMain.handle('window:close', (event) => {
    const win = BrowserWindow.fromWebContents(event.sender)
    win?.close()
  })

  // Mouse event control for click-through
  ipcMain.on('window:setIgnoreMouseEvents', (event, ignore: boolean) => {
    const win = BrowserWindow.fromWebContents(event.sender)
    if (ignore) {
      win?.setIgnoreMouseEvents(true, { forward: true })
    } else {
      win?.setIgnoreMouseEvents(false)
    }
  })

  // Window positioning
  ipcMain.handle('window:setPosition', (event, x: number, y: number) => {
    const win = BrowserWindow.fromWebContents(event.sender)
    win?.setPosition(Math.round(x), Math.round(y))
  })

  ipcMain.handle('window:getBounds', (event) => {
    const win = BrowserWindow.fromWebContents(event.sender)
    return win?.getBounds()
  })

  // Privacy-safe desktop awareness: rectangle only.
  ipcMain.handle('desktop:getActiveWindowBounds', () => getActiveWindowBounds())
}
