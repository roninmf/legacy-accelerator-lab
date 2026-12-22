echo -off
echo Reading SocketCommonRcConfig only. No firmware write is requested.
.\setup_var.efi SocketCommonRcConfig:0x00(2)
.\setup_var.efi SocketCommonRcConfig:0x04(2)
echo Expected current baseline before the trial: 0x0000 and 0x0000
