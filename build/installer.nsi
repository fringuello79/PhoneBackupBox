; PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
Unicode true
!include "MUI2.nsh"
!ifndef VER
  !define VER "0.0.0"
!endif
!define CHIAVE "Software\Microsoft\Windows\CurrentVersion\Uninstall\PhoneBackupBox"
Name "PhoneBackupBox"
OutFile "PhoneBackupBox-${VER}-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\PhoneBackupBox"
RequestExecutionLevel user
SetCompressor /SOLID lzma
VIProductVersion "${VER}.0"
VIAddVersionKey "ProductName" "PhoneBackupBox"
VIAddVersionKey "FileDescription" "Installazione di PhoneBackupBox"
VIAddVersionKey "FileVersion" "${VER}"
VIAddVersionKey "LegalCopyright" "(c) 2026 fringuello79 - GPL-3.0-or-later"
!define MUI_ICON "icona.ico"
!define MUI_UNICON "icona.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\PhoneBackupBox.exe"
!define MUI_FINISHPAGE_RUN_TEXT "Apri PhoneBackupBox"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Italian"
!insertmacro MUI_LANGUAGE "English"

Section
  ; toglie solo i file della versione precedente (la cartella e' sempre quella del programma)
  RMDir /r "$INSTDIR\_internal"
  SetOutPath "$INSTDIR"
  File /r "..\dist\PhoneBackupBox\*.*"
  WriteUninstaller "$INSTDIR\Disinstalla.exe"
  CreateShortcut "$SMPROGRAMS\PhoneBackupBox.lnk" "$INSTDIR\PhoneBackupBox.exe"
  CreateShortcut "$DESKTOP\PhoneBackupBox.lnk" "$INSTDIR\PhoneBackupBox.exe"
  WriteRegStr HKCU "${CHIAVE}" "DisplayName" "PhoneBackupBox"
  WriteRegStr HKCU "${CHIAVE}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${CHIAVE}" "Publisher" "fringuello79"
  WriteRegStr HKCU "${CHIAVE}" "DisplayIcon" "$INSTDIR\PhoneBackupBox.exe"
  WriteRegStr HKCU "${CHIAVE}" "UninstallString" '"$INSTDIR\Disinstalla.exe"'
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\PhoneBackupBox.lnk"
  Delete "$DESKTOP\PhoneBackupBox.lnk"
  RMDir /r "$INSTDIR\_internal"
  RMDir /r "$INSTDIR\licenze"
  Delete "$INSTDIR\PhoneBackupBox.exe"
  Delete "$INSTDIR\Disinstalla.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${CHIAVE}"
SectionEnd
