import { execFile } from 'child_process'
import { promisify } from 'util'

const execFileAsync = promisify(execFile)
const MIN_WINDOW_SIZE = 120

export interface ActiveWindowSample {
  pid: number
  visible: boolean
  minimized: boolean
  left: number
  top: number
  right: number
  bottom: number
}

export interface ActiveWindowBounds {
  x: number
  y: number
  width: number
  height: number
}

function isFiniteNumber(value: unknown): value is number {
  return typeof value === 'number' && Number.isFinite(value)
}

export function sanitizeActiveWindowBounds(
  sample: unknown,
  petpalPid = process.pid,
  platform = process.platform,
): ActiveWindowBounds | null {
  if (platform !== 'win32' || !sample || typeof sample !== 'object') return null

  const candidate = sample as Partial<ActiveWindowSample>
  if (
    !isFiniteNumber(candidate.pid)
    || candidate.pid === petpalPid
    || candidate.visible !== true
    || candidate.minimized !== false
    || !isFiniteNumber(candidate.left)
    || !isFiniteNumber(candidate.top)
    || !isFiniteNumber(candidate.right)
    || !isFiniteNumber(candidate.bottom)
  ) {
    return null
  }

  const width = candidate.right - candidate.left
  const height = candidate.bottom - candidate.top
  if (width < MIN_WINDOW_SIZE || height < MIN_WINDOW_SIZE) return null

  return {
    x: candidate.left,
    y: candidate.top,
    width,
    height,
  }
}

const ACTIVE_WINDOW_RECT_SCRIPT = String.raw`
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class PetPalWindowProbe {
  [StructLayout(LayoutKind.Sequential)]
  public struct Rect { public int Left; public int Top; public int Right; public int Bottom; }
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hwnd, out Rect rect);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hwnd);
  [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr hwnd);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint pid);
}
'@
$hwnd = [PetPalWindowProbe]::GetForegroundWindow()
if ($hwnd -eq [IntPtr]::Zero) { exit 0 }
$rect = New-Object PetPalWindowProbe+Rect
[uint32]$windowPid = 0
[void][PetPalWindowProbe]::GetWindowThreadProcessId($hwnd, [ref]$windowPid)
if ($windowPid -eq __PETPAL_PID__) { exit 0 }
if (-not [PetPalWindowProbe]::GetWindowRect($hwnd, [ref]$rect)) { exit 0 }
[pscustomobject]@{
  pid = $windowPid
  visible = [PetPalWindowProbe]::IsWindowVisible($hwnd)
  minimized = [PetPalWindowProbe]::IsIconic($hwnd)
  left = $rect.Left
  top = $rect.Top
  right = $rect.Right
  bottom = $rect.Bottom
} | ConvertTo-Json -Compress
`

export async function getActiveWindowBounds(): Promise<ActiveWindowBounds | null> {
  if (process.platform !== 'win32') return null

  try {
    const script = ACTIVE_WINDOW_RECT_SCRIPT.replace('__PETPAL_PID__', String(process.pid))
    const { stdout } = await execFileAsync(
      'powershell.exe',
      ['-NoProfile', '-NonInteractive', '-Command', script],
      { timeout: 2000, windowsHide: true },
    )
    const output = stdout.trim()
    return output
      ? sanitizeActiveWindowBounds(JSON.parse(output))
      : null
  } catch {
    return null
  }
}
