from pathlib import Path

# Insert a no-response restart command in the Daly2 BLE driver.
p = Path("/app/bmslib/models/daly2.py")
s = p.read_text()
anchor = "    async def set_switch(self, switch: str, state: bool):\n"
method = '''    async def restart_bms(self):
        """Restart the Daly2 controller; this firmware reboots without a Modbus echo."""
        if not self.client or not self.client.is_connected or not self.UUID_TX:
            raise RuntimeError("Daly2 BMS is not connected")
        req = _write_request(0x00F0, 0x0001)
        self.logger.warning("daly2 sending BMS restart command: %s", req.hex())
        await self.client.write_gatt_char(self.UUID_TX, req, response=False)

'''
if anchor not in s:
    raise SystemExit("Daly2 insertion point not found")
p.write_text(s.replace(anchor, method + anchor, 1))

# Add MQTT discovery + command subscription for the Daly2-only button.
p = Path("/app/bmslib/mqtt_util.py")
s = p.read_text()
anchor = "def subscribe_set_soc(mqtt_client: paho.Client, device_topic, bms: BtBms, counter_write=None):\n"
fn = '''def publish_daly_restart_button(client, device_topic, bms):
    """Publish a retained Home Assistant restart button for Daly2 BLE only."""
    from bmslib.models.daly2 import Daly2Bt
    if not isinstance(bms, Daly2Bt):
        return
    node_id = device_topic.replace('/', '_')
    command_topic = f"homeassistant/button/{node_id}/restart/press"
    config_topic = f"homeassistant/button/{node_id}/restart/config"
    payload = {
        "name": "Restart BMS controller",
        "unique_id": f"{device_topic}__restart_bms",
        "command_topic": command_topic,
        "payload_press": "PRESS",
        "device": hass_device_json(device_topic, None, None),
        "entity_category": "config",
        "icon": "mdi:restart",
    }
    mqtt_single_out(client, config_topic, json.dumps(payload), retain=True)

    async def restart(payload_text):
        if payload_text != "PRESS":
            logger.warning("Ignoring unexpected Daly restart payload: %r", payload_text)
            return
        logger.warning("Restart requested for Daly2 BMS %s from Home Assistant", bms.name)
        await bms.restart_bms()

    mqtt_client.subscribe(command_topic, qos=2)
    _switch_callbacks[command_topic] = restart


'''
if anchor not in s:
    raise SystemExit("MQTT insertion point not found")
p.write_text(s.replace(anchor, fn + anchor, 1))

# Register the button on the sampler's first sample; discovery config is retained.
p = Path("/app/bmslib/sampling.py")
s = p.read_text()
anchor_import = "    publish_soc_count, publish_cell_capacity\n"
if anchor_import not in s:
    raise SystemExit("Sampling import insertion point not found")
s = s.replace(anchor_import, "    publish_soc_count, publish_cell_capacity, publish_daly_restart_button\n", 1)
anchor = "            if self.num_samples == 0 and sample.switches and mqtt_client:\n"
call = "            if self.num_samples == 0 and mqtt_client:\n                publish_daly_restart_button(mqtt_client, self.mqtt_topic_prefix, bms)\n\n"
if anchor not in s:
    raise SystemExit("Sampling call insertion point not found")
p.write_text(s.replace(anchor, call + anchor, 1))
