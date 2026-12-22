echo -off
echo ================================================================
echo WARNING: THIS SCRIPT WRITES TWO UEFI FIRMWARE VALUES.
echo Expected targets: offset 0x00 = 0x0200, offset 0x04 = 0x0004
echo Do not continue without explicit approval and physical recovery access.
echo ================================================================
pause
.\setup_var.efi --write_on_demand SocketCommonRcConfig:0x00(2)=0x0200 SocketCommonRcConfig:0x04(2)=0x0004
echo Readback follows. No reboot is automatic.
.\setup_var.efi SocketCommonRcConfig:0x00(2)
.\setup_var.efi SocketCommonRcConfig:0x04(2)
echo Expected readback: 0x0200 and 0x0004
echo Type exit and boot Ubuntu directly. Do not enter F2 and Apply.
