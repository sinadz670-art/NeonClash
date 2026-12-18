# Playing together

## One phone

1. Open Two Players. Choose rules and an arena.
2. Choose P1, then P2. Hold opposite ends in landscape.
3. Each player gets a movement pad, aim pad, lightning skill and mine control. P1 has a chevron marker, P2 a bar. In Settings → Controls, Face to face swaps the right-side controls vertically. The arena stays fixed for both players.
4. Drag to aim or hold the aim pad center to fire toward a visible opponent. Tap Rematch to keep the pairing.

## Two phones without internet

1. Connect both phones to the same Wi-Fi. Alternatively start a hotspot on one phone, connect the other to it, and host on the hotspot phone. Mobile data is unnecessary for gameplay.
2. Host chooses Nearby → Create Room, sets the rules, arena and tank, then creates the room. Note the Host IP entry.
3. Guest chooses Nearby → Find Games, chooses a tank and opens Find Room. Select the discovered room. If discovery is blocked, enter the host’s local IPv4 address on the keypad and tap Join Room. On a hotspot, the gateway shown in the guest’s Wi-Fi details is usually the host.
4. Both players tap Ready. The host taps Start Match. P1 is the host, P2 the guest. The displayed latency includes the packet send interval.
5. The LAN menu leaves the shared simulation running with neutral input for the player using the menu. A missing peer suspends host advancement after a short grace period. Keep both game processes open to recover the session after a temporary interruption.
6. Rematch returns each player to the lobby ready for the next game. The host starts again. Leave Room or Main Menu closes the session.

## Desktop loopback

Run `.\launch.cmd` and `.\launch.cmd guest` in two terminals. Use the same Nearby menus and enter `127.0.0.1` on the guest. Each process uses a different profile. A single keyboard sends input to the focused window. For a fully driven two-window check, run `.\.venv\Scripts\python.exe -m tools.lan_check` with port 41672 free.

## Troubleshooting

- Use a trusted private network. Rooms are discoverable and the transport is unencrypted. The first guest takes the only guest slot.
- Check the host address when several interfaces are shown. A virtual adapter can appear alongside Wi-Fi. Loopback only reaches the same computer.
- Discovery uses UDP 41672. Gameplay and the lobby use TCP 41672. Client isolation, VPNs, firewall settings or hotspot policies can prevent peers from reaching one another. Manual IP can bypass a broadcast restriction, but cannot bypass client isolation. Never forward the port to the public internet.
- Use matching protocol versions. Automatic reconnection uses the original address and the same live session. If an IP changes, a process is killed, or the room closes, create a new room.
- This build targets API 36. If local socket access is denied, the UI can display an access or connection error. Check Wi-Fi and system restrictions. Solo and same-device play do not require sockets.

## REFORGED

Use **Practice together** in Two Players. Both players move, both fire and then each activates a skill. The drill awards no XP. Advanced settings hold player-two sensitivity, the firing toggle and layout editor. A shared layout moves both sets of pads together.

The lobby continuously tests the link with existing timestamp echoes. Its median uses up to 12 recent samples and includes application scheduling. A timeout is a reason to check both phones’ networks. It cannot prove the phones are on different subnets. Check matching versions and host IP if discovery fails. A live session can resume after a short interruption. Closing the host ends the room. Use 1.1.0 on both devices for matching balance and ability totals.
