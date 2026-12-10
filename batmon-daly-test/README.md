# BatMON Daly Restart Test

This is a separate Home Assistant add-on based on upstream BatMON 2.37, pinned to:

`fl4p/batmon-ha@a1767496bfc4dbb6a8ce3cc88541eecbe619dfb5`

## Install

1. In Home Assistant, add this repository as an add-on repository:
   `https://github.com/sunishnet/batmon-daly-restart`
2. Install **BatMON Daly Restart Test**. Its add-on slug is `batmon-daly-test`; it is separate from the existing `batmon` add-on.
3. Configure the BMS device in the test add-on options. Do not run both add-ons against the same BLE BMS at the same time: only one client should own the BLE connection.
4. Start the test add-on and confirm normal telemetry first.

## Restart button

For Daly2 BLE devices, the add-on publishes a Home Assistant MQTT button named **Restart BMS controller**. Pressing it sends Modbus function 0x06 to register 0x00F0 with value 0x0001, directly over the active BLE write characteristic. It deliberately does not wait for a Modbus echo because the controller is expected to reboot.

This is a controller restart command, not a factory reset. The register behavior is experimental and has not yet been verified against your physical BMS. Test only when the battery system is in a safe state and the load/charging arrangement can tolerate a brief BMS communications interruption.

The button is only exposed for BatMON's Daly2 BLE driver, not the legacy Daly driver or other BMS types.
