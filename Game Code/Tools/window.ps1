# If the Unreal window is minimised it cannot draw. Put it back behind all other windows, without taking the keyboard.
Add-Type @'
using System; using System.Runtime.InteropServices;
public class NW { [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h,int c); [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int w,int t,uint f); }
'@
Get-Process UnrealEditor -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -like 'NorthernSkyCity*' } | ForEach-Object { if([NW]::IsIconic($_.MainWindowHandle)){ [void][NW]::ShowWindow($_.MainWindowHandle,4); [void][NW]::SetWindowPos($_.MainWindowHandle,[IntPtr]1,0,0,0,0,0x13); 'window back' } }
