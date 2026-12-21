$os = Get-CimInstance Win32_OperatingSystem
"LastBoot: $($os.LastBootUpTime)"
$drv = Get-CimInstance Win32_PnPSignedDriver -Filter "DeviceName like '%RTX 3060%'" -ErrorAction SilentlyContinue
if ($drv) {
  "DriverDate: $($drv.DriverDate)"
  "DriverVersion: $($drv.DriverVersion)"
}
$pending = Test-Path "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending"
"RebootPending(CBS): $pending"
