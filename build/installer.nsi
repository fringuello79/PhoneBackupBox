; PhoneBackupBox — © 2026 fringuello79 — GPL-3.0-or-later
Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"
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
!define MUI_FINISHPAGE_RUN_TEXT "$(APRI)"
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Italian"
!insertmacro MUI_LANGUAGE "English"
LangString APRI ${LANG_ITALIAN} "Apri PhoneBackupBox"
LangString APRI ${LANG_ENGLISH} "Open PhoneBackupBox"

Section
  ; se il programma e' ancora aperto aspetta che si chiuda (fino a 30 secondi), poi lo chiede
  ${If} ${FileExists} "$INSTDIR\PhoneBackupBox.exe"
    StrCpy $1 0
    ${Do}
      ClearErrors
      FileOpen $0 "$INSTDIR\PhoneBackupBox.exe" a
      ${IfNot} ${Errors}
        FileClose $0
        ${ExitDo}
      ${EndIf}
      IntOp $1 $1 + 1
      ${If} $1 > 60
        MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "Chiudi PhoneBackupBox e riprova.$\nClose PhoneBackupBox and try again." /SD IDCANCEL IDRETRY +2
        Abort
        StrCpy $1 0
      ${EndIf}
      Sleep 500
    ${Loop}
  ${EndIf}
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
  ; aggiornamento partito dal programma: lo riapre
  ${GetParameters} $0
  ClearErrors
  ${GetOptions} $0 "/RIAPRI" $1
  ${IfNot} ${Errors}
    Exec '"$INSTDIR\PhoneBackupBox.exe"'
  ${EndIf}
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
  ; le scelte ricordate dal programma
  DeleteRegKey HKCU "Software\fringuello79\PhoneBackupBox"
  DeleteRegKey /ifempty HKCU "Software\fringuello79"
SectionEnd
