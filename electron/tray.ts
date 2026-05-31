import { Tray, Menu, nativeImage, BrowserWindow, app } from 'electron'

let tray: Tray | null = null

export function setupTray(getMainWindow: () => BrowserWindow | null) {
  // Create a simple tray icon (16x16 placeholder)
  const icon = nativeImage.createFromBuffer(
    // Minimal 16x16 PNG - paw icon placeholder
    Buffer.from(
      'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAADklEQVQ4jWNgGAWDEwAAAhAAASMnzfEAAAAASUVORK5CYII=',
      'base64'
    )
  )

  tray = new Tray(icon)
  tray.setToolTip('PetPal - AI Desk Pet')

  const contextMenu = Menu.buildFromTemplate([
    {
      label: 'Show Pets',
      click: () => {
        getMainWindow()?.show()
        getMainWindow()?.focus()
      },
    },
    {
      label: 'Hide Pets',
      click: () => {
        getMainWindow()?.hide()
      },
    },
    { type: 'separator' },
    {
      label: 'Settings',
      click: () => {
        getMainWindow()?.show()
        getMainWindow()?.webContents.send('settings:open')
      },
    },
    {
      label: '始终置顶',
      type: 'checkbox',
      checked: false,
      click: (menuItem) => {
        getMainWindow()?.setAlwaysOnTop(menuItem.checked, 'floating')
      },
    },
    { type: 'separator' },
    {
      label: 'Quit',
      click: () => {
        app.quit()
      },
    },
  ])

  tray.setContextMenu(contextMenu)

  tray.on('click', () => {
    const mainWindow = getMainWindow()
    if (mainWindow?.isVisible()) {
      mainWindow.hide()
    } else {
      mainWindow?.show()
      mainWindow?.focus()
    }
  })
}

export function destroyTray() {
  if (tray) {
    tray.destroy()
    tray = null
  }
}
