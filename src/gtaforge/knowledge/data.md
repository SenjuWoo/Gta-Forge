# Game data and add-on packs (vehicles, handling, weapons, weather, sound)

Read from the installed Enhanced 1.0.1158.16 archives (`gtaforge find`, `gtaforge rpf extract`);
no pack built from this page has been loaded in game yet.

| Want | File in the game |
|---|---|
| How a vehicle drives | `common.rpf/data/handling.meta`; DLC vehicles in their own pack's `common/data/handling.meta` |
| Vehicle definition | `common.rpf/data/levels/gta5/vehicles.meta`, colours and mod kits `carcols.meta`, spawn colours `carvariations.meta` |
| Weapon stats | `common.rpf/data/ai/weapons.meta` (newer copy in `update/update.rpf`); DLC weapons one file each, `common/data/ai/weapon_<name>.meta` |
| Weapon models, attachments | `weaponarchetypes.meta`, `ai/weaponcomponents.meta`, `ai/weaponanimations.meta` |
| Weather, time of day look | `common.rpf/data/levels/gta5/weather.xml` (newer copy in `update/update.rpf`), `common.rpf/data/timecycle/*.xml` |
| Sound | wave packs `.awc`; sound and game data `x64/audio/*.dat54.rel`, `*.dat151.rel` |

A file can exist several times: `gtaforge find handling.meta` lists every copy. Start from the newest
(`update/`, then the DLC pack that owns the item), or a patch that is already in the game is undone.

## Add-on pack (how the game's own DLC is built)

`dlcpacks/<pack>/dlc.rpf` holds:

- `setup2.xml` (`SSetupData`): `deviceName` (`dlc_<pack>`), `datFile` (`content.xml`), `nameHash`, `type`
  (`EXTRACONTENT_COMPAT_PACK`), `order`, and `contentChangeSetGroups` with `GROUP_STARTUP`.
- `content.xml` (`CDataFileMgr__ContentsOfDataFileXml`): every file under `dataFiles` as
  `dlc_<pack>:/common/data/...` with its `fileType`, then the change set that enables it.
- `fileType` values: `HANDLING_FILE`, `VEHICLE_METADATA_FILE`, `CARCOLS_FILE`, `VEHICLE_VARIATION_FILE`,
  `VEHICLE_LAYOUTS_FILE`, `WEAPONINFO_FILE`, `WEAPON_METADATA_FILE`, `WEAPONCOMPONENTSINFO_FILE`,
  `WEAPON_ANIMATIONS_FILE`, `TEXTFILE_METAFILE`, `AUDIO_WAVEPACK`, `AUDIO_SOUNDDATA`, `AUDIO_GAMEDATA`,
  `DLC_ITYP_REQUEST`, `RPF_FILE` (nested model and texture archives).

The pack is listed in `update/update.rpf/common/data/dlclist.xml` as `<Item>dlcpacks:/<pack>/</Item>`. Copy a shipped pack's two XML files and cut
them down instead of writing them from memory:

```
gtaforge rpf extract "<game>/update/x64/dlcpacks/mpchristmas3/dlc.rpf" --pattern setup2.xml --out ref
gtaforge rpf extract "<game>/update/x64/dlcpacks/mpchristmas3/dlc.rpf" --pattern content.xml --out ref
gtaforge rpf pack <folder> --out dlc.rpf
```

## Script or data?

A change that happens while playing (spawn on a key, infinite ammo, a trainer menu, weather on demand, a
bodyguard, a mission) is a script and touches no game file. A change to how the game's own things are defined
(handling, damage values, a new car model) is data.
