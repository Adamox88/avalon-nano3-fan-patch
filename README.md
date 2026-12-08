# Avalon Nano 3 – Fan (Tachometer / RPM) Firmware Patch

[English](#english) | [Magyar](#magyar)

---

## English

This patched firmware allows you to use aftermarket replacement fans (2-wire, 3-wire, or 4-wire fans with a different tachometer signal) in the **Canaan Avalon Nano 3** without triggering a `fan error` shutdown.

### Why is this patch needed?

The Avalon Nano 3 runs Linux on a **Kendryte K230 (RISC-V 64-bit)** SoC, where `/mnt/heater/app/btcminer` manages cooling:

* **PWM output (channel 2):** `40,000 ns` period (**25 kHz** standard PWM frequency), 25% startup duty cycle.
* **RPM feedback (Tachometer, channel 1):** `get_fan_rotate_speed` and `get_all_fans_rotate_speed` read `/sys/class/pwm/pwmchip0/pwm1/capture` and calculate `RPM = Hz × 30`.

If a replacement fan does not provide a tachometer signal (e.g., 2-wire fan) or outputs an incompatible signal, `btcminer` reports `0 RPM` / error and halts operation.

### What does the patch do?

In `heater_nano3_master_image_fanpatch.img`, the `btcminer` binary is patched on both application partitions (**app A** and **app B**):

* **Valid tach signal:** If the fan provides a valid RPM signal, the real RPM is still used.
* **Missing or invalid tach signal:** Instead of returning `0 RPM` / `-1`, the firmware falls back to reporting **2000 RPM** (`0x7d0`) so the device does not shut down with a fan error.
* **Safety & control:** **25 kHz PWM speed control** and **chip overheat protection** remain fully active.

#### Technical Details
* **Architecture:** Kendryte K230 (`RISCV:LE:64:RV64GC`), 128 MB SPI NAND image (UBI / UBIFS)
* **Patched functions (`btcminer`):**
  * `get_fan_rotate_speed` (`0xb72f0`) – returns `2000` (`addi a0, zero, 2000`) on capture error
  * `get_all_fans_rotate_speed` (`0xb7320`) – writes `2000` to `g_fan_status` on capture error
* **Patched UBIFS data nodes:** `0x45fc7f0` (app A) and `0x55fc7f0` (app B), with recalculated UBIFS CRC-32 (`0xc3bb928d`).

### Flashing Instructions

1. Download **`AvalonNano3_Recovery_Tool_V1.0`** (includes `KendryteBurningTool-AvalonNano3.exe` and the stock firmware): [MinerFixes download link](https://minerfixes.com/download/view?key=A248E8365409A87F). Keep a backup of the original stock `heater_nano3_master_image.img`.
2. Connect the Avalon Nano 3 to your PC via USB.
   * If Windows does not recognize the device, use `zadig-2.8.exe` (included in the tool, or download from [zadig.akeo.ie](https://zadig.akeo.ie/)) to install the required USB driver.
3. Open **`KendryteBurningTool-AvalonNano3.exe`**.
4. Select **`heater_nano3_master_image_fanpatch.img`** and flash the device.
5. Reboot and **monitor temperatures in the web interface** during initial testing to ensure your replacement fan provides adequate cooling.

### Bug Reports & Feedback

If you experience any issues or unexpected behavior, please open an [Issue](https://github.com/Adamox88/avalon-nano3-fan-patch/issues) and describe the problem in as much detail as possible, including:
* Replacement fan model, voltage, and wire count (2/3/4-pin)
* Exact symptoms, error messages, or logs from the web interface
* Observed chip temperatures and RPM readings

### Disclaimer

> **Use at your own risk!**
> Because a missing tachometer signal falls back to a fixed `2000 RPM`, if the fan physically stalls or disconnects, the device will only detect the issue via rising chip temperatures (thermal protection) rather than immediately from 0 RPM. Always ensure your replacement fan has sufficient airflow and is securely connected.

---

## Magyar

Ez a módosított firmware lehetővé teszi, hogy a **Canaan Avalon Nano 3** készülékben utángyártott (2, 3 vagy eltérő tachométer-jelű 4 vezetékes) ventilátorokat is lehessen használni anélkül, hogy a készülék ventilátorhibával (`fan error`) letiltana.

### Miért szükséges ez a módosítás?

Az Avalon Nano 3 egy **Kendryte K230 (RISC-V 64-bit)** alapú Linux rendszert futtat, amelyen a `/mnt/heater/app/btcminer` program vezérli a hűtést:

* **PWM kimenet (2-es csatorna):** `40 000 ns` periódusidő (**25 kHz** szabványos PWM frekvencia), 25% indulási kitöltéssel.
* **Fordulatszám-mérés (Tachométer, 1-es csatorna):** A `get_fan_rotate_speed` és `get_all_fans_rotate_speed` függvények a `/sys/class/pwm/pwmchip0/pwm1/capture` bemenetről mérik a ventilátor fordulatszámát (`RPM = Hz × 30`).

Ha a beépített ventilátor nem ad tachométer-jelet (pl. 2 vezetékes) vagy a jel nem megfelelő, a `btcminer` `0 RPM`-et / hibát jelez, és leállítja a működést.

### Mit csinál a patch?

A `heater_nano3_master_image_fanpatch.img` fájlban mindkét alkalmazáspartíción (**app A** és **app B**) módosítva lett a `btcminer` bináris:

* **Valós jel esetén:** ha a ventilátor ad érvényes tachométer-jelet, a rendszer továbbra is a **valós fordulatszámot** használja.
* **Hiányzó vagy hibás jel esetén:** a `0 RPM` / `-1` hibaérték helyett automatikusan **2000 RPM**-et (`0x7d0`) jelent a rendszernek, így nem tilt le ventilátorhibával.
* **Védelem és vezérlés:** a **25 kHz-es PWM szabályozás** és a **chip túlmelegedés elleni hővédelme** változatlanul aktív marad.

#### Technikai részletek
* **Architektúra:** Kendryte K230 (`RISCV:LE:64:RV64GC`), 128 MB SPI NAND image (UBI / UBIFS)
* **Módosított függvények (`btcminer`):**
  * `get_fan_rotate_speed` (`0xb72f0`) – hibaágon `addi a0, zero, 2000`
  * `get_all_fans_rotate_speed` (`0xb7320`) – hibaágon `2000` írása a `g_fan_status` mezőbe
* **Módosított UBIFS blokkok:** `0x45fc7f0` (app A) és `0x55fc7f0` (app B), újraszámolt UBIFS CRC-32 ellenőrzőösszeggel (`0xc3bb928d`).

### Telepítés (Flashelés)

1. Töltsd le az **`AvalonNano3_Recovery_Tool_V1.0`** csomagot (tartalmazza a `KendryteBurningTool-AvalonNano3.exe` programot és a gyári firmware-t): [MinerFixes letöltési link](https://minerfixes.com/download/view?key=A248E8365409A87F). Őrizd meg az eredeti gyári `heater_nano3_master_image.img` fájlt biztonsági mentésként.
2. Csatlakoztasd az Avalon Nano 3 készüléket USB-n a számítógéphez.
   * Ha a Windows nem ismeri fel az eszközt, használd a `zadig-2.8.exe` programot (benne van a csomagban, vagy letölthető innen: [zadig.akeo.ie](https://zadig.akeo.ie/)) a megfelelő USB driver telepítéséhez.
3. Indítsd el a **`KendryteBurningTool-AvalonNano3.exe`** programot.
4. Tallózd be a **`heater_nano3_master_image_fanpatch.img`** fájlt, és indítsd el a flashelést.
5. Indítsd újra a készüléket, és az első használatkor **figyeld a webes felületen a hőmérsékletet**, hogy az új ventilátor megfelelően hűti-e a gépet.

### Hibabejelentés és visszajelzés

Ha bármilyen hibát vagy szokatlan működést tapasztalsz, kérlek nyiss egy [Issue-t](https://github.com/Adamox88/avalon-nano3-fan-patch/issues), és írd le a problémát a lehető legrészletesebben:
* A használt ventilátor típusa, feszültsége és vezetékszáma (2/3/4 pines)
* A pontos jelenség, hibaüzenet vagy a webes felület naplója (log)
* A mért chip-hőmérsékletek és fordulatszám-adatok

### Figyelmeztetés

> **Csak saját felelősségre használd!**
> Mivel hiányzó tachométer-jel esetén a rendszer fix `2000 RPM`-et lát, ha a ventilátor mechanikusan megállna vagy lecsúszna a csatlakozója, a készülék nem azonnal a fordulatszám-esésből, hanem csak a chip melegedéséből (hővédelem) fogja észrevenni a hibát. Mindig győződj meg róla, hogy az új ventilátor megfelelő légszállítással rendelkezik és stabilan van rögzítve.
