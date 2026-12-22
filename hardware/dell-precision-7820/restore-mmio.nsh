echo -off
echo ================================================================
echo RESTORE: writes the two trial fields back to observed baseline 0x0000.
echo It does not delete or replace the complete UEFI variable.
echo ================================================================
pause
.\setup_var.efi --write_on_demand SocketCommonRcConfig:0x00(2)=0x0000 SocketCommonRcConfig:0x04(2)=0x0000
echo Readback follows. No reboot is automatic.
.\setup_var.efi SocketCommonRcConfig:0x00(2)
.\setup_var.efi SocketCommonRcConfig:0x04(2)
echo Expected restored readback: 0x0000 and 0x0000
