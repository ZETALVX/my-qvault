Unicode true
Name "MY-QVAULT - ZETALVX"
OutFile "${OUTPUT}"
InstallDir "$LOCALAPPDATA\Programs\My-Qvaul"
RequestExecutionLevel user
SetCompressor zlib
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
!define REG "Software\Microsoft\Windows\CurrentVersion\Uninstall\My-Qvaul"
Section
 SetOutPath "$INSTDIR"
 File /r "${PAYLOAD}\*"
 WriteUninstaller "$INSTDIR\Uninstall.exe"
 Delete "$SMPROGRAMS\My-Qvaul - Zetalvx.lnk"
 CreateShortcut "$SMPROGRAMS\MY-QVAULT - ZETALVX.lnk" "$INSTDIR\python\pythonw.exe" '-E -s -B "$INSTDIR\MY-QVAULT.pyw"' "$INSTDIR\assets\vault.ico"
 WriteRegStr HKCU "${REG}" "DisplayName" "MY-QVAULT - ZETALVX"
 WriteRegStr HKCU "${REG}" "Publisher" "ZetaLvX"
 WriteRegStr HKCU "${REG}" "DisplayVersion" "0.5.2"
 WriteRegStr HKCU "${REG}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
 Delete "$SMPROGRAMS\MY-QVAULT - ZETALVX.lnk"
 !include "${MANIFEST}"
 Delete "$INSTDIR\Uninstall.exe"
 RMDir "$INSTDIR"
 DeleteRegKey HKCU "${REG}"
SectionEnd
