' Background silent launcher for toon_tool.py watch
' Place in: Personality_Base\01_TOON_Spec_and_Formatting\Launch_TOON_Watch.vbs
Option Explicit

Dim objShell, objFSO, strScriptDir, strVaultRoot, strCmd, strLockFile, objLock

Set objShell = CreateObject("WScript.Shell")
Set objFSO = CreateObject("Scripting.FileSystemObject")

strScriptDir = objFSO.GetParentFolderName(WScript.ScriptFullName)
strVaultRoot = objFSO.GetParentFolderName(strScriptDir)

' Ensure .toon_backups exists for watch PID/log tracking
Dim strBackupDir
strBackupDir = objFSO.BuildPath(strVaultRoot, ".toon_backups")
If Not objFSO.FolderExists(strBackupDir) Then
    objFSO.CreateFolder(strBackupDir)
End If

' Run hidden (window style 0) via PowerShell helper so logs and PID are captured cleanly
strCmd = "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & _
         objFSO.BuildPath(strScriptDir, "Manage_TOON_Watch.ps1") & """ -Action start -Silent"

objShell.Run strCmd, 0, False
