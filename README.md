<div align="center">

# Mangalore Simulator

### NorthernSky City and 5 km of Mangaluru, as a city you can walk through.

**A walkable city simulator, built in Unreal Engine 5.9 from open map data, Python scripts and Blender models.**

Walk out of the gate. Follow the road to Pumpwell. Watch the monsoon come in.<br>
Press F6 and fly over the whole city.

<br>

<a href="#picture-tour"><img src="https://img.shields.io/badge/See_the_pictures-7C3AED?style=for-the-badge" alt="See the pictures" /></a>
<a href="#how-the-development-went"><img src="https://img.shields.io/badge/Read_the_story-BE185D?style=for-the-badge" alt="Read the story" /></a>
<a href="#how-it-is-made"><img src="https://img.shields.io/badge/How_it_is_made-0F766E?style=for-the-badge" alt="How it is made" /></a>
<a href="#build-the-game-again"><img src="https://img.shields.io/badge/Build_it_again-334155?style=for-the-badge" alt="Build it again" /></a>

<br><br>

<img src="https://img.shields.io/badge/Status-Beta,_for_testing-C2410C?style=flat-square" alt="Status: beta, for testing" />
<img src="https://img.shields.io/badge/Built-22_to_26_December_2026-6D28D9?style=flat-square" alt="Built 22 to 26 December 2026" />
<img src="https://img.shields.io/badge/Game_files-In_the_owner's_cloud_drive-334155?style=flat-square" alt="Game files are in the project owner's cloud drive" />

<br>

<img src="https://img.shields.io/badge/Unreal_Engine_5.9-0E1128?style=flat-square&logo=unrealengine&logoColor=white" alt="Unreal Engine 5.9" />
<img src="https://img.shields.io/badge/Blender_5.3-E87D0D?style=flat-square&logo=blender&logoColor=white" alt="Blender 5.3" />
<img src="https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/C%2B%2B-00599C?style=flat-square&logo=cplusplus&logoColor=white" alt="C++" />
<img src="https://img.shields.io/badge/OpenStreetMap_data-7EBC6F?style=flat-square&logo=openstreetmap&logoColor=white" alt="OpenStreetMap data" />
<img src="https://img.shields.io/badge/Built_with_Claude-D97757?style=flat-square&logo=claude&logoColor=white" alt="Built with Claude" />

<br><br>
<a href="./Pictures/Model%20and%20picture%20side%20by%20side.jpg"><img src="./Pictures/Model%20and%20picture%20side%20by%20side.jpg" alt="NorthernSky City: the grey model with its measurements on the left, the finished picture on the right" width="1000" /></a>

<sub>Left: the plain model with its real measurements. Right: the finished picture, golden evening. Same model, same camera, rendered in Blender.</sub>

</div>

<br>

> [!IMPORTANT]
> **This is just a simulator.** It was built for testing, for learning and for fun, and it is a **beta**. We tried to make it match the real map as closely as we could, but of course it can't be a hundred percent real. Roads, hills, house positions and house sizes come from real open map data. Most house fronts, colours, windows, gates, small shops and people are invented. Please don't use it for navigation, planning or anything serious.

> [!NOTE]
> **This repository holds the code, the scripts, the pictures and this document.** The city itself (12 GB of maps, models and surfaces) and the Blender files are too big for GitHub. **The game files are in the project owner's cloud drive**, as one packed file, `Mangalore simulator.7z`. With this repository alone the game can't be opened or built.

<table>
<tr>
<td width="33%" valign="top">
<strong>The home, in detail</strong><br><br>
All three towers of NorthernSky City, the gate, the garden, the pool, the clubhouse with its rooms, both parking levels, the lobby, a working lift and one flat you can enter.
</td>
<td width="34%" valign="top">
<strong>A whole city around it</strong><br><br>
About 82,000 houses, real hills and roads, the railway, the Netravati, the harbour and the sea, plus 278 real buildings and shop fronts at their real places.
</td>
<td width="33%" valign="top">
<strong>Weather, traffic, life</strong><br><br>
13 moods from sunrise mist to a rainy night, moving traffic that brakes for you, people with umbrellas, food carts, temples, birds, dogs and cows.
</td>
</tr>
</table>

## Explore

| See | Understand | Do |
| :--- | :--- | :--- |
| [Picture tour](#picture-tour) | [What is real and what is not](#what-is-real-and-what-is-not) | [Controls and menus](#controls-and-menus) |
| [The 13 moods](#the-13-moods) | [The project in numbers](#the-project-in-numbers) | [Build the game again](#build-the-game-again) |
| [From grey blocks to a photo](#from-grey-blocks-to-a-photo) | [How it is made](#how-it-is-made) | [Change something later](#change-something-later) |
| [How the development went](#how-the-development-went) | [AI models we used](#ai-models-we-used) | [Troubleshooting](#troubleshooting) |
| [Packing it, and the fun we had](#packing-it-and-the-fun-we-had) | [The Codex reports, point by point](#the-codex-reports-point-by-point) | [Known bugs and what is still open](#known-bugs-and-what-is-still-open) |
| [Problems and how we fixed them](#problems-and-how-we-fixed-them) | [Speed](#speed) | [Credits and licences](#credits-and-licences) |

Many sections open when you click on them.

---

## What is real and what is not

We tried hard to match the real place, and we want to be honest about where it stops.

| Part | How real | Where it comes from |
| :--- | :--- | :--- |
| Position, outline and size of houses | **Real**, about 1 to 3 m exact | Overture Maps, OpenStreetMap, Google Open Buildings (open data) |
| Height of houses | **Mostly real**, can be wrong by one floor | Google Open Buildings 2.5D |
| Hills, slopes, river bed | **Real for big shapes**. One height every 30 m, so small bumps are missing | GEDTM30 ground model |
| Roads, lanes, railway | **Real lines**. Most widths are estimated | OpenStreetMap (a width was given for only 94 of 12,735 road pieces) |
| Where trees stand and how high they are | **Real**. The kind of tree is a guess | Meta / WRI tree height map |
| NorthernSky City: towers, gate, pool, garden | **Close to real**, checked against photos and drawings | Builder's drawings, public photos, the owner's own phone videos |
| Clubhouse rooms | **Close**. Room sizes are estimated from video | Four phone videos and six answers from the owner |
| 278 real buildings and shop fronts | **Similar, not exact copies**. Back sides are simple | Built from photos that were only looked at, sizes from the map |
| 29 petrol pumps | **Right company** (two are guesses), standard model per brand | OpenStreetMap and company lists |
| 2,878 shop names on fronts | **Real names**, invented boards | OpenStreetMap, Overture Places |
| Every other house front, colour, window, gate | **Invented by rules** | Our own scripts |
| About 10,100 other boards, all number plates, snack brands | **Invented** | Our own drawings |
| People and faces | **Invented** | Epic MetaHuman |

> [!NOTE]
> **No map picture and no street photo is inside the game.** The city comes from open data. Photos were only looked at, the way a painter looks at a street. For the shape of the home and of the old Pumpwell bridge, public photos, map views and Street View were used as a guide, so check those parts before you ever publish anything. *Google Open Buildings* is something else: a free data set that Google publishes under an open licence.

[Back to top](#mangalore-simulator)

---

## The project in numbers

| The city | | The home | |
| :--- | ---: | :--- | ---: |
| Playable area | about 10 x 10 km | Towers | 3, each ground + 28 floors |
| Around home, in detail | 5 km radius | Height of a tower | about 98 m |
| Houses | about 82,400 | Distance tower A to B, B to C | 75 m, 92.5 m |
| Different house models | 439 | Tower C is turned by | about 19 degrees |
| Parts that dress the houses | about 600,000 | Parts in the first tower model | 4,747 |
| Real buildings and shop fronts | 278 places | Lamps with shadows | 864 |
| Road length tested by script | 818 km | Walk test through the compound | 2.9 km, 24 places |
| Trees near roads and houses | about 262,000 | Clubhouse places reached in the test | 32 of 32 |
| Far trees | about 274,000 | Parked vehicles at home | 298 |
| Gates | about 35,900 | Flats you can enter | 1, on floor 14 |
| Poles | about 33,600 | Working lifts | 2 (Tower A and clubhouse) |

| The code | | The work | |
| :--- | ---: | :--- | ---: |
| Python for the game | 414 files, 24,086 lines | From first message to packed file | 4 days |
| Python for Blender | 66 files, 7,488 lines | Messages in the chat, both sides | about 600 |
| Python for the building factory | 100 files, 5,695 lines | Answers from AI models | 5,705 |
| Shell and PowerShell | 69 files | Tool calls by the AI | 9,348 |
| C++ | 8 files, 410 lines | Helper agents sent out | 74 |

<sub>The numbers on the right come from the saved chat, counted on 26 December 2026 just before this README was written.</sub>

[Back to top](#mangalore-simulator)

---

## Picture tour

Click any picture to open it in full size.

### The 4K photo set

Eight views, rendered in Blender at 3840 x 2160 with real sky photos. More about them in [From grey blocks to a photo](#from-grey-blocks-to-a-photo).

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers.jpg"><img src="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers.jpg" alt="Golden evening between the towers" width="480" /></a><br>
<strong>Golden evening between the towers</strong><br><sub>The sun stands exactly between two towers.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/02%20Before%20sunrise%20at%20the%20pool.jpg"><img src="./Pictures/Photos%204K/02%20Before%20sunrise%20at%20the%20pool.jpg" alt="Before sunrise at the pool" width="480" /></a><br>
<strong>Before sunrise at the pool</strong><br><sub>Tower A with its lit sign, mirrored in the water.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/03%20Pink%20dusk%20-%20towers%20from%20the%20garden.jpg"><img src="./Pictures/Photos%204K/03%20Pink%20dusk%20-%20towers%20from%20the%20garden.jpg" alt="Pink dusk from the garden" width="480" /></a><br>
<strong>Pink dusk from the garden</strong><br><sub>Lit windows against a pink and purple sky.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/04%20Netravati%20river%20and%20bridges.jpg"><img src="./Pictures/Photos%204K/04%20Netravati%20river%20and%20bridges.jpg" alt="The Netravati and its bridges" width="480" /></a><br>
<strong>The Netravati and its bridges</strong><br><sub>Tiled roofs, palms and the wide river.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/05%20Pumpwell%20in%20golden%20light.jpg"><img src="./Pictures/Photos%204K/05%20Pumpwell%20in%20golden%20light.jpg" alt="Pumpwell in golden light" width="480" /></a><br>
<strong>Pumpwell in golden light</strong><br><sub>The flyover from above.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/06%20The%20city%20down%20to%20the%20sea.jpg"><img src="./Pictures/Photos%204K/06%20The%20city%20down%20to%20the%20sea.jpg" alt="The city down to the sea" width="480" /></a><br>
<strong>The city down to the sea</strong><br><sub>Green city, open water, evening sun.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/07%20Storm%20clouds%20over%20the%20towers.jpg"><img src="./Pictures/Photos%204K/07%20Storm%20clouds%20over%20the%20towers.jpg" alt="Storm clouds over the towers" width="480" /></a><br>
<strong>Storm clouds over the towers</strong><br><sub>All three towers before the rain.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/08%20Night%20-%20light%20trails%20to%20the%20towers.jpg"><img src="./Pictures/Photos%204K/08%20Night%20-%20light%20trails%20to%20the%20towers.jpg" alt="Night, light trails to the towers" width="480" /></a><br>
<strong>Night, light trails to the towers</strong><br><sub>Cars on NH66, drawn as light trails.</sub>
</td>
</tr>
</table>

### Inside the game: home

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/45%20Your%20gate%2C%20winter%20morning.jpg"><img src="./Pictures/Game%20Screenshots/45%20Your%20gate%2C%20winter%20morning.jpg" alt="The gate, winter morning" width="480" /></a><br>
<strong>The gate, winter morning</strong><br><sub>Long shadows and clear light.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/46%20Your%20three%20cars%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/46%20Your%20three%20cars%2C%20golden%20evening.jpg" alt="Three cars, golden evening" width="480" /></a><br>
<strong>Three cars, golden evening</strong><br><sub>A grey Etios, plus a Duster and a Swift that stand in for two cars we had no free model for.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/47%20Home%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/47%20Home%2C%20golden%20evening.jpg" alt="Home, golden evening" width="480" /></a><br>
<strong>Home, golden evening</strong><br><sub>The yard inside the gate.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/48%20Lane%20near%20home%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/48%20Lane%20near%20home%2C%20golden%20evening.jpg" alt="A lane near home" width="480" /></a><br>
<strong>A lane near home</strong><br><sub>Quiet, as it should be.</sub>
</td>
</tr>
</table>

### Inside the game: the city

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/49%20State%20Bank%2C%20hot%20afternoon.jpg"><img src="./Pictures/Game%20Screenshots/49%20State%20Bank%2C%20hot%20afternoon.jpg" alt="State Bank, hot afternoon" width="480" /></a><br>
<strong>State Bank, hot afternoon</strong><br><sub>Shops, a food seller and a bend in the road.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/50%20Hampankatta%20bazaar%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/50%20Hampankatta%20bazaar%2C%20golden%20evening.jpg" alt="Hampankatta, golden evening" width="480" /></a><br>
<strong>Hampankatta, golden evening</strong><br><sub>An auto rickshaw close up.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/58%20Mangaladevi%20temple%2C%20hot%20afternoon.jpg"><img src="./Pictures/Game%20Screenshots/58%20Mangaladevi%20temple%2C%20hot%20afternoon.jpg" alt="Near Mangaladevi temple" width="480" /></a><br>
<strong>Near Mangaladevi temple</strong><br><sub>Temple tower at the end of the street.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/59%20Kadri%20temple%2C%20sunrise.jpg"><img src="./Pictures/Game%20Screenshots/59%20Kadri%20temple%2C%20sunrise.jpg" alt="Near Kadri temple, sunrise" width="480" /></a><br>
<strong>Near Kadri temple, sunrise</strong><br><sub>One of 149 temple towers.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/60%20Bus%20stop%2C%20noon.jpg"><img src="./Pictures/Game%20Screenshots/60%20Bus%20stop%2C%20noon.jpg" alt="Bus stop, noon" width="480" /></a><br>
<strong>Bus stop, noon</strong><br><sub>Board in Kannada and English, people waiting in the shade.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/62%20Road%20to%20the%20hill%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/62%20Road%20to%20the%20hill%2C%20golden%20evening.jpg" alt="Road to the hill" width="480" /></a><br>
<strong>Road to the hill</strong><br><sub>Real slopes from the height data.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/63%20Old%20tiled%20houses%20after%20the%20rain.jpg"><img src="./Pictures/Game%20Screenshots/63%20Old%20tiled%20houses%20after%20the%20rain.jpg" alt="Old tiled houses after the rain" width="480" /></a><br>
<strong>Old tiled houses after the rain</strong><br><sub>A quiet lane with porches and damp walls.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/64%20Quiet%20road%20near%20Hampankatta%2C%20golden%20evening.jpg"><img src="./Pictures/Game%20Screenshots/64%20Quiet%20road%20near%20Hampankatta%2C%20golden%20evening.jpg" alt="Quiet road near Hampankatta" width="480" /></a><br>
<strong>Quiet road near Hampankatta</strong><br><sub>Laterite soil at the edge of the road.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/56%20River%2C%20sunrise%20with%20mist.jpg"><img src="./Pictures/Game%20Screenshots/56%20River%2C%20sunrise%20with%20mist.jpg" alt="The river at sunrise" width="480" /></a><br>
<strong>The river at sunrise</strong><br><sub>Mist over the water.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/57%20Sunset%20over%20the%20palms.jpg"><img src="./Pictures/Game%20Screenshots/57%20Sunset%20over%20the%20palms.jpg" alt="Sunset over the palms" width="480" /></a><br>
<strong>Sunset over the palms</strong><br><sub>The last light of the day.</sub>
</td>
</tr>
</table>

### Same place, different mood

<table>
<tr>
<td width="33%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/52%20Pumpwell%20shops%2C%20monsoon.jpg"><img src="./Pictures/Game%20Screenshots/52%20Pumpwell%20shops%2C%20monsoon.jpg" alt="Monsoon" width="320" /></a><br>
<strong>Monsoon</strong>
</td>
<td width="33%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/53%20Pumpwell%20shops%2C%20after%20the%20rain.jpg"><img src="./Pictures/Game%20Screenshots/53%20Pumpwell%20shops%2C%20after%20the%20rain.jpg" alt="After the rain" width="320" /></a><br>
<strong>After the rain</strong>
</td>
<td width="33%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/54%20Pumpwell%20shops%2C%20dark%20night.jpg"><img src="./Pictures/Game%20Screenshots/54%20Pumpwell%20shops%2C%20dark%20night.jpg" alt="Dark night" width="320" /></a><br>
<strong>Dark night</strong>
</td>
</tr>
</table>

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/51%20Hampankatta%20bazaar%2C%20rainy%20night.jpg"><img src="./Pictures/Game%20Screenshots/51%20Hampankatta%20bazaar%2C%20rainy%20night.jpg" alt="Hampankatta, rainy night" width="480" /></a><br>
<strong>Hampankatta, rainy night</strong><br><sub>Warm shops, wet road.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/55%20Pumpwell%20flyover%2C%20rainy%20night.jpg"><img src="./Pictures/Game%20Screenshots/55%20Pumpwell%20flyover%2C%20rainy%20night.jpg" alt="Pumpwell flyover, rainy night" width="480" /></a><br>
<strong>Pumpwell flyover, rainy night</strong><br><sub>With its own lamps under the bridge.</sub>
</td>
</tr>
</table>

### Menus and maps

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/67%20Exe%2C%20menu.jpg"><img src="./Pictures/Game%20Screenshots/67%20Exe%2C%20menu.jpg" alt="Start menu" width="480" /></a><br>
<strong>Start menu</strong><br><sub>Logo, menu and a calm picture of the river.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/44%20Menus%20in%20the%20game.jpg"><img src="./Pictures/Game%20Screenshots/44%20Menus%20in%20the%20game.jpg" alt="Menus in the game" width="480" /></a><br>
<strong>Menus in the game</strong><br><sub>Start menu, places, settings and the outline map.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/18%20Mangalore%205%20km%20map.jpg"><img src="./Pictures/Game%20Screenshots/18%20Mangalore%205%20km%20map.jpg" alt="The 5 km map data" width="480" /></a><br>
<strong>The 5 km map data</strong><br><sub>66,880 houses, roads, places and heights before anything was built.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/19%20Mangalore%20-%20hills%20and%20road%20slopes.jpg"><img src="./Pictures/Game%20Screenshots/19%20Mangalore%20-%20hills%20and%20road%20slopes.jpg" alt="Hills and road slopes" width="480" /></a><br>
<strong>Hills and road slopes</strong><br><sub>From sea level up to 110 m.</sub>
</td>
</tr>
</table>

<details>
<summary><strong>More pictures: the first evening, the clubhouse, before and after</strong></summary>

<br>

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/01%20First%20evening%20-%20towers%2C%20garden%2C%20pool%2C%20lobby.jpg"><img src="./Pictures/Game%20Screenshots/01%20First%20evening%20-%20towers%2C%20garden%2C%20pool%2C%20lobby.jpg" alt="The first evening in Unreal" width="480" /></a><br>
<strong>The first evening in Unreal</strong><br><sub>22 December: towers, garden, pool and lobby.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/04%20Your%20man%20-%20before%20going%20into%20Unreal.jpg"><img src="./Pictures/Game%20Screenshots/04%20Your%20man%20-%20before%20going%20into%20Unreal.jpg" alt="The first walking man" width="480" /></a><br>
<strong>The first walking man</strong><br><sub>Made by hand. Later replaced by a MetaHuman in a hoodie.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/05%20He%20walks%21%20First%20pictures%20from%20inside%20the%20game.jpg"><img src="./Pictures/Game%20Screenshots/05%20He%20walks%21%20First%20pictures%20from%20inside%20the%20game.jpg" alt="He walks" width="480" /></a><br>
<strong>He walks</strong><br><sub>The first pictures from inside the game.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/03%20Evening%20lights%20-%20city%2C%20court%2C%20floor%2014%2C%20play%20area.jpg"><img src="./Pictures/Game%20Screenshots/03%20Evening%20lights%20-%20city%2C%20court%2C%20floor%2014%2C%20play%20area.jpg" alt="Evening lights" width="480" /></a><br>
<strong>Evening lights</strong><br><sub>City, court, floor 14 and play area.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/12%20Clubhouse%20after%20your%20videos.jpg"><img src="./Pictures/Game%20Screenshots/12%20Clubhouse%20after%20your%20videos.jpg" alt="The clubhouse, rebuilt after real videos" width="480" /></a><br>
<strong>The clubhouse, rebuilt after real videos</strong><br><sub>Table tennis, foosball, gym, yoga and washroom.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/16%20Clubhouse%20entrance%20on%20G%20floor.jpg"><img src="./Pictures/Game%20Screenshots/16%20Clubhouse%20entrance%20on%20G%20floor.jpg" alt="The clubhouse entrance" width="480" /></a><br>
<strong>The clubhouse entrance</strong><br><sub>Corrected after six questions and answers.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/20%20Mangalore%20-%20first%20walk%20inside%20the%20game.jpg"><img src="./Pictures/Game%20Screenshots/20%20Mangalore%20-%20first%20walk%20inside%20the%20game.jpg" alt="First walk through the city" width="480" /></a><br>
<strong>First walk through the city</strong><br><sub>The morning after the first city night.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/23%20Mangalore%20-%20NorthernSky%20from%20above.jpg"><img src="./Pictures/Game%20Screenshots/23%20Mangalore%20-%20NorthernSky%20from%20above.jpg" alt="NorthernSky from above" width="480" /></a><br>
<strong>NorthernSky from above</strong><br><sub>The home inside the finished city.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/24%20Mangalore%20-%20Netravati%20bridges%20from%20above.jpg"><img src="./Pictures/Game%20Screenshots/24%20Mangalore%20-%20Netravati%20bridges%20from%20above.jpg" alt="The Netravati bridges" width="480" /></a><br>
<strong>The Netravati bridges</strong><br><sub>From above, first city version.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/28%20Mangalore%20-%20before%20and%20after%20golden.jpg"><img src="./Pictures/Game%20Screenshots/28%20Mangalore%20-%20before%20and%20after%20golden.jpg" alt="Before and after the golden sky" width="480" /></a><br>
<strong>Before and after the golden sky</strong><br><sub>Same places, new light.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/32%20Mangalore%20-%20three%20times%20of%20day%2C%20new%20flyovers.jpg"><img src="./Pictures/Game%20Screenshots/32%20Mangalore%20-%20three%20times%20of%20day%2C%20new%20flyovers.jpg" alt="Three times of day" width="480" /></a><br>
<strong>Three times of day</strong><br><sub>The first version of the light system.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/37%20Mangalore%20-%20new%20walls%2C%20before%20and%20now.jpg"><img src="./Pictures/Game%20Screenshots/37%20Mangalore%20-%20new%20walls%2C%20before%20and%20now.jpg" alt="New walls, before and now" width="480" /></a><br>
<strong>New walls, before and now</strong><br><sub>Our own wall surfaces from Blender.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/42%20Before%20and%20now.jpg"><img src="./Pictures/Game%20Screenshots/42%20Before%20and%20now.jpg" alt="Before and now" width="480" /></a><br>
<strong>Before and now</strong><br><sub>The quality rebuild of 23 December.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/40%20No%20more%20lego.jpg"><img src="./Pictures/Game%20Screenshots/40%20No%20more%20lego.jpg" alt="No more Lego" width="480" /></a><br>
<strong>No more Lego</strong><br><sub>Every own model got round edges.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/36%20Walls%20made%20in%20Blender.jpg"><img src="./Pictures/Game%20Screenshots/36%20Walls%20made%20in%20Blender.jpg" alt="Walls made in Blender" width="480" /></a><br>
<strong>Walls made in Blender</strong><br><sub>12 of our own wall surfaces.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/38%20Free%20models%20-%20all%20in%20one%20picture.jpg"><img src="./Pictures/Game%20Screenshots/38%20Free%20models%20-%20all%20in%20one%20picture.jpg" alt="601 free models" width="480" /></a><br>
<strong>601 free models</strong><br><sub>All of them on one picture.</sub>
</td>
</tr>
</table>

**The very first Blender pictures, 22 December 2026**

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/First%20tower%20at%20sunset.jpg"><img src="./Pictures/Older%20Renders/First%20tower%20at%20sunset.jpg" alt="The first tower" width="480" /></a><br>
<strong>The first tower</strong><br><sub>Tower A alone, on the first day.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/All%20three%20towers%20at%20sunset.jpg"><img src="./Pictures/Older%20Renders/All%20three%20towers%20at%20sunset.jpg" alt="All three towers" width="480" /></a><br>
<strong>All three towers</strong><br><sub>A few hours later.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Whole%20compound%20from%20above.jpg"><img src="./Pictures/Older%20Renders/Whole%20compound%20from%20above.jpg" alt="The whole compound" width="480" /></a><br>
<strong>The whole compound</strong><br><sub>Towers, clubhouse, courts and garden.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Swimming%20pool%20at%20sunset.jpg"><img src="./Pictures/Older%20Renders/Swimming%20pool%20at%20sunset.jpg" alt="The swimming pool" width="480" /></a><br>
<strong>The swimming pool</strong><br><sub>This picture later became the colour target for the whole game.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Clubhouse%20gym.jpg"><img src="./Pictures/Older%20Renders/Clubhouse%20gym.jpg" alt="The gym" width="480" /></a><br>
<strong>The gym</strong><br><sub>Before we had real videos.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Living%20room%20of%20a%20flat.jpg"><img src="./Pictures/Older%20Renders/Living%20room%20of%20a%20flat.jpg" alt="A flat on floor 14" width="480" /></a><br>
<strong>A flat on floor 14</strong><br><sub>Furnished in Blender.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Round%20lift%20hall.jpg"><img src="./Pictures/Older%20Renders/Round%20lift%20hall.jpg" alt="The round lift hall" width="480" /></a><br>
<strong>The round lift hall</strong><br><sub>4.75 m wide, as on the plan.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Older%20Renders/Towers%20from%20the%20west%2C%20realism%20pass.jpg"><img src="./Pictures/Older%20Renders/Towers%20from%20the%20west%2C%20realism%20pass.jpg" alt="After the first realism pass" width="480" /></a><br>
<strong>After the first realism pass</strong><br><sub>Real hills, real tree positions.</sub>
</td>
</tr>
</table>

</details>

[Back to top](#mangalore-simulator)

---

## Controls and menus

The start menu has **Continue**, **New walk** (starts inside the gate) and **Choose a place** (14 places, for example Pumpwell, Hampankatta, Central Station and the Netravati bridge).

| Key | What it does |
| :--- | :--- |
| **W A S D** | Walk |
| **Shift** | Run |
| **Mouse** | Look around |
| **Space** | Jump |
| **E** | Use: lift, call button, door |
| **M** | Map of the whole city. Wheel = zoom, hold and pull = move |
| **Esc** | Menu: resume, map, settings, main menu, quit |
| **F6** | Fly with a free camera, and F6 again to come back to your body |
| **F7** | Hide everything on the screen, for clean pictures |

**While flying:** W A S D and the mouse, Space goes up, Ctrl goes down, Shift is fast, Alt is slow, and the mouse wheel changes the speed (1 to 40 m per second). Your body stays where it was, and the city keeps moving.

<details>
<summary><strong>All settings</strong></summary>

| Page | What you can change |
| :--- | :--- |
| **Game** | View through the eyes (standard) or from behind as in GTA, view width, head movement, own body visible, walking speed, run on hold or on press, hints |
| **World** | Mood of the city (13), streets wet or dry, street lamps, number of people, number of vehicles, wind |
| **Graphics** | Low, Medium, High, Ultra or own mix. Pictures per second: 30, 40, 60, 90, 120, 144, 240 or no limit. Window size up to full screen, VSync, sharpness, brightness, glow, film grain |
| **Advanced** | Shadows, light, reflections, surfaces, trees and plants, view distance, one by one |
| **Sound** | Volume of the different sounds |
| **Controls** | Mouse speed, invert mouse, list of all keys |

On an RTX 4060 laptop use **High**. Ultra is too heavy.

</details>

### The 13 moods

Change them under **Esc, Settings, World, Mood of the city**. A mood stays until you choose another one. In rain, people in the open take umbrellas, and under roofs it stays dry.

| Clear | Evening | Rain | Night |
| :--- | :--- | :--- | :--- |
| Sunrise with river mist | Golden evening | Monsoon drizzle | Moonlit night |
| Winter morning | Sunset over the sea | Monsoon heavy rain, with thunder | Dark night |
| Sunny winter day | Blue hour | After the rain | Rainy night |
| Hot summer afternoon | | | |

<details>
<summary><strong>The numbers behind the moods</strong></summary>

Every mood is one row of numbers in `Tools/Mangalore/build/moods.py`. The sun positions fit Mangaluru: on 21 December the sun rises at 6:48 in the east-south-east and sets at 18:09 over the sea.

| Mood | Sun strength | Sky strength | Sun height | Haze | Rain | Wet ground | Wind |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sunrise with river mist | 3.2 | 1.45 | 6.5° | 0.0105 | 0 | 0 | 0.5 |
| Winter morning | 8.9 | 2.15 | 15.5° | 0.0058 | 0 | 0 | 0.7 |
| Sunny winter day | 13.6 | 4.1 | 43° | 0.0034 | 0 | 0 | 1.0 |
| Hot summer afternoon | 14.0 | 4.9 | 46° | 0.0048 | 0 | 0 | 1.0 |
| Golden evening | 8.1 | 1.95 | 11.5° | 0.0062 | 0 | 0 | 1.0 |
| Sunset over the sea | 2.6 | 1.15 | 4.2° | 0.0085 | 0 | 0 | 1.0 |
| Blue hour | 0 | 0.36 | below | 0.0080 | 0 | 0 | 1.0 |
| Monsoon drizzle | 0 | 2.1 | hidden | 0.0125 | 0.38 | 1 | 1.2 |
| Monsoon heavy rain | 0 | 0.95 | hidden | 0.0300 | 1.0 | 1 | 2.2 |
| After the rain | 6.9 | 2.35 | 13° | 0.0060 | 0 | 1 | 1.0 |
| Moonlit night | 0.34 (moon) | 0.105 | 38° | 0.0060 | 0 | 0 | 1.0 |
| Dark night | 0 | 0.12 | none | 0.0060 | 0 | 0 | 1.0 |
| Rainy night | 0 | 0.14 | none | 0.0150 | 0.75 | 1 | 1.4 |

</details>

[Back to top](#mangalore-simulator)

---

## How the development went

Everything started with one question: *can you build my home in Blender?* Four days later it was a walkable city.

The owner of the project had already used Blender and Unreal Engine for test projects of their own, long before this one. **This time the goal was to work together with AI and take that understanding to the next level.** They set the direction, made the decisions, checked the results, and said clearly when something looked wrong. The AI wrote the code, the scripts and the texts.

```mermaid
flowchart LR
    A[22 Dec<br/>Home in Blender] --> B[22 Dec, evening<br/>Home walkable in Unreal]
    B --> C[Night to 23 Dec<br/>5 km city]
    C --> D[23 Dec<br/>Realism and quality rebuild]
    D --> E[Night to 24 Dec<br/>Moods, rain, dressed houses]
    E --> F[24 Dec<br/>First exe, real buildings, beta]
    F --> G[25 Dec<br/>Traffic, fly camera, 4K photos]
    G --> H[26 Dec<br/>Packed into one file]
```

<sub>All times are the local time of the laptop.</sub>

<details open>
<summary><strong>Day 1, Tuesday 22 December 2026: from an empty Blender to a walkable home</strong></summary>

| Time | What happened |
| :--- | :--- |
| 10:59 | First message. Blender was already installed, and the plan was to see how far a real place can go with AI. |
| 11:06 to 11:39 | Research. The spacing of the towers, their shape, 29 levels, about 3.05 m per floor, the red honeycomb pattern, plants, gate and roads. The official plan was compared with public map views and photos. |
| 11:57 to 12:23 | **Tower A.** One script builds the whole tower in about 2 seconds from 4,747 parts. |
| 12:30 to 13:57 | The compound: gate, ramps, two parking levels, garden, courts, pool, clubhouse, a furnished floor 14 and the area around it. 38 pictures. |
| 13:58 to 14:10 | Towers B and C. |
| 14:13 | *"It looks so cartoon."* The reason: 263 materials, and only 3 of them used real photos. Fog had also killed the colours of the map. |
| 14:36 to 17:06 | **First realism pass:** real hill heights, sea and river, the Western Ghats, about 645,000 plants, 30,000 houses with real windows, five light settings. The whole build took 57 seconds. |
| 17:23 to 17:35 | A sunset series, stopped after one full picture and 19 previews. |
| 17:37 | **The idea to make a game.** Unreal was chosen, Twinmotion was skipped because it has no real gameplay. |
| 17:42 to 18:50 | Second research round about the inside: lobby, lifts, corridors. Ten mistakes in the model were found and fixed. |
| 18:58 | Empty Unreal project connected and tested. |
| 19:10 to 21:57 | **The home in Unreal.** 159 different shapes, 10 main surfaces with 232 variants. A man you can steer, a lift, a door, people, sounds, parked cars. He walked 2.9 km through 24 places by himself, and everything that blocked him was fixed. 67 to 78 fps. |
| 22:11 to 22:47 | **Four phone videos of the real clubhouse arrived.** The inside was rebuilt after them. |
| 22:53 to 23:19 | Six doubts, shown one by one as pictures with *real* and *mine* side by side. After the answers, the entrance, the stairs, the washrooms and the way to the pool were corrected. |
| 23:20 | *"Still why it looks cartoonish?"* Five reasons were written down: too clean, lamps without shadows, shapes too simple, empty rooms, colours too strong. |
| 23:21 | The next wish: almost all of Mangaluru. |

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/02%20The%20real%20city%20around%20NorthernSky.jpg"><img src="./Pictures/Game%20Screenshots/02%20The%20real%20city%20around%20NorthernSky.jpg" alt="The city as a background" width="480" /></a><br>
<strong>The city as a background</strong><br><sub>On the first evening, the city was only a view.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/13%20Inside%20the%20game%20-%20clubhouse%20after%20your%20videos.jpg"><img src="./Pictures/Game%20Screenshots/13%20Inside%20the%20game%20-%20clubhouse%20after%20your%20videos.jpg" alt="The clubhouse, walked through" width="480" /></a><br>
<strong>The clubhouse, walked through</strong><br><sub>After the real videos.</sub>
</td>
</tr>
</table>

</details>

<details>
<summary><strong>Day 2, Wednesday 23 December 2026: the city appears overnight, then everything gets better</strong></summary>

| Time | What happened |
| :--- | :--- |
| 23:43 to 01:00 | **Learning how Mangaluru looks.** Ten helper agents looked for street pictures at the same time, which was too much for one browser. In the end 474 good pictures were sorted by area and by thing. They were only used to look at. |
| 01:12 | *"Build the full 5 km. I'm going to sleep, so don't stop."* |
| 01:12 to 07:54 | **The city night.** Ground, roads, 82,459 houses from 439 models, trees, gates, poles, shops, 29 petrol pumps, the railway, the river, the harbour and the sea. An underpass was added at the home entrance. |
| 08:11 | The whole road net was tested in 17 seconds: an invisible shape as big as a person was pushed along 818 km of road. 13 trees and 2 bikes stood in the way and were removed. |
| 08:17 to 09:07 | A golden sky from a real 16K sky photo, with moving clouds. |
| 10:16 to 16:02 | **Realism pass at 720p, locked to 30 pictures per second.** New man (MetaHuman, hoodie, recorded walk), eight different town people, three times of day, real shadows from lamps, car paint, full shelves, stations with platforms, two real flyovers. |
| about 14:00 | The graphics card stopped several times. The first suspect was the surface of white window frames. |
| 16:03 | A very good looking Unreal city project was studied as a **quality target**. Measuring both showed that the main fault was colour, not darkness. |
| 16:52 to 17:31 | 601 free models downloaded (13.8 GB), 12 of our own wall surfaces made in Blender. |
| 17:46 to 23:32 | **The quality rebuild.** 1,101 cleaned models, 176 kinds placed on the map, real grass, round edges on all own models, straight road lines, the Pumpwell flyover with Warli paintings, the view through the eyes, menus, loading screen, seven settings pages and an outline map. |

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/22%20Mangalore%20-%20from%20above.jpg"><img src="./Pictures/Game%20Screenshots/22%20Mangalore%20-%20from%20above.jpg" alt="The city from above" width="480" /></a><br>
<strong>The city from above</strong><br><sub>After the first city night.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/27%20Mangalore%20-%20golden%20evening%20in%20the%20game.jpg"><img src="./Pictures/Game%20Screenshots/27%20Mangalore%20-%20golden%20evening%20in%20the%20game.jpg" alt="Golden evening" width="480" /></a><br>
<strong>Golden evening</strong><br><sub>The new sky, a few hours later.</sub>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/30%20Mangalore%20-%20new%20cars%2C%20people%20and%20shops.jpg"><img src="./Pictures/Game%20Screenshots/30%20Mangalore%20-%20new%20cars%2C%20people%20and%20shops.jpg" alt="New cars, people and shops" width="480" /></a><br>
<strong>New cars, people and shops</strong><br><sub>During the realism pass.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/43%20Mangalore%20now.jpg"><img src="./Pictures/Game%20Screenshots/43%20Mangalore%20now.jpg" alt="The end of the day" width="480" /></a><br>
<strong>The end of the day</strong><br><sub>After the quality rebuild.</sub>
</td>
</tr>
</table>

</details>

<details>
<summary><strong>Day 3, Thursday 24 December 2026: moods, the first exe, real buildings and the beta</strong></summary>

| Time | What happened |
| :--- | :--- |
| 00:11 | **The first Codex audit** was read. Its numbers were repeated and matched. |
| 00:35 to 00:54 | A master plan with 9 steps, more research on light, shadow and weather. |
| 01:00 to 05:40 | **The second night.** All 9 steps: 13 moods with rain and thunder, 1,970 new street lamps, new vehicles with glass, 82,422 houses dressed by rules, food carts, tailors, temple towers, recorded walks. After that, 36 random street views were checked, and 12,215 crates and barrels that hung in the air came down to the floor. |
| 02:00 to 04:00 | **The graphics card crash was found and cured** (see [Problems](#problems-and-how-we-fixed-them)). |
| 08:37 to 09:27 | **The first exe.** 6.7 GB, 8 GB of memory instead of 20. |
| 10:09 to 10:31 | First long play, with a monitor running in the background. *"Too much hanging and slow."* The cause was found the same hour: 546,000 solid bodies. |
| 10:42 to 12:22 | A list of 5,022 places in Mangaluru. 510 were chosen, their coordinates checked, and 1,263 outdoor photos collected to look at. |
| 12:17 to 12:49 | Six local AI models installed. **City Centre Mall** was built by hand as the first real building. |
| 13:01 to 20:00 | **Building factory, version 1.** It ran alone on the laptop. About 40 % of the buildings had problems. |
| 16:45 to 17:11 | Free online models were tried (Kimi and others). They never answered in time, so we stayed with local models. |
| 17:41 to 20:35 | **Building factory, version 2.** 184 buildings, 0 failed. |
| 20:59 to 22:44 | **The beta.** Only things near you are loaded, 278 real places, darker nights, limits up to 240. A steady 60 on High at 14 of 14 test places. |

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/61%20All%20new%20pictures%20in%20one.jpg"><img src="./Pictures/Game%20Screenshots/61%20All%20new%20pictures%20in%20one.jpg" alt="After the second night" width="480" /></a><br>
<strong>After the second night</strong><br><sub>16 new pictures on one sheet.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Game%20Screenshots/65%20Exe%2C%20bus%20stop%20Hampankatta.jpg"><img src="./Pictures/Game%20Screenshots/65%20Exe%2C%20bus%20stop%20Hampankatta.jpg" alt="Out of the first exe" width="480" /></a><br>
<strong>Out of the first exe</strong><br><sub>Bus stop at Hampankatta.</sub>
</td>
</tr>
</table>

</details>

<details>
<summary><strong>Day 4, Friday 25 December 2026: honest feedback, traffic, and the end of the game work</strong></summary>

| Time | What happened |
| :--- | :--- |
| 14:32 | Two more Codex files, about materials, roads and a living city. |
| 14:51 to 14:54 | The roads around State Bank were laid next to the real map. Almost every line fitted within about 5 m. |
| 14:55 | *"I couldn't recognise where I was."* An important lesson: **you don't recognise a place by its road lines, but by what stands there.** Only 278 of 82,000 houses are real. |
| 15:15 | Eight screenshots with bugs: no roof under the Pumpwell bridge, blinking walls, letters in the air, a wrong entrance. |
| 15:24 to 15:45 | The compound wall was open in three places and got closed. 35 palms got a trunk picture. |
| 15:53 to 16:39 | **The biggest part of the Codex list:** moving traffic in C++, the F6 camera, wind, real glass for about 940 cars, paved ways to 221 real buildings, concrete roads, the bridge closed from below, animals that move. |
| 16:43 | **The game was closed as a beta.** |
| 17:14 to 18:46 | Eight 4K photo sets in Blender, watched live in the open window. |
| 18:53 to 19:30 | Everything moved into one clean folder. Old copies were deleted. |
| evening | Unreal, Blender and the finished exe were removed from the laptop to get space. Raw city data and unused models were deleted. |

</details>

<details>
<summary><strong>Day 5, Saturday 26 December 2026: small enough to keep</strong></summary>

The folder shrank from 61 GB to 16.75 GB by cleaning, and then to **11.7 GB** by packing. How that went is told in [Packing it, and the fun we had](#packing-it-and-the-fun-we-had). After that, this README was written.

</details>

### What was wished for, and what became of it

| Wish | Result |
| :--- | :--- |
| All three towers and the whole compound | **Done** |
| Walk like in GTA, view from behind | **Done**, later changed to a view through the eyes. The view from behind is still in the settings |
| One lift, one flat to visit | **Done** |
| Clubhouse like in the real videos | **Done**, party hall and room sizes are guesses |
| The full 5 km, no small sample first | **Done** in one night |
| Every petrol pump | **29 built**. The one next to the home entrance has a standard model, not the real look |
| Light that feels real, clouds, night with lamps | **Done**, 13 moods |
| Rain, puddles, monsoon | **Done** |
| Every house different, with balcony, pipes, tank | **Done** by rules |
| Loading only what is near, no hanging | **Done**, the 8 to 13 second freeze is gone |
| Real places: malls, hospitals, churches, shops | **278 placed**, similar but not exact |
| Three own cars at the gate | **1 of 3.** The Etios is there. A Duster and a Swift stand in for the BR-V and the Kwid |
| Traffic and buses | **Done** for driving and stopping. Nobody gets on or off |
| A friend can recognise the streets | **Not reached.** That needs more real buildings, street by street |
| A Windows exe | **Done**, several times. The last one was deleted to save space and can be built again |
| 20 to 30 pictures in 4K | **8 sets** finished, then stopped because that was enough |

[Back to top](#mangalore-simulator)

---

## AI models we used

This project was also a test of what AI can build today.

### The ones that did the work

| Model | Answers | Text written | What it did |
| :--- | ---: | ---: | :--- |
| **Claude Opus 5.6** | 4,756 | 9.3 million tokens | Almost everything: planning, all scripts, Blender, Unreal, C++, tests, fixes, this README |
| **Claude Sonnet 5.6** | 805 | 1.0 million tokens | Helper agents: looking for pictures, collecting places and photos, downloads, preparing models |
| **Claude Haiku 5.5** | 108 | 0.2 million tokens | Small repeated jobs such as lists |
| **Claude Fable 5.2** | 36 | 0.1 million tokens | A short part of the work |
| **OpenAI Codex** | | | Five written reports. It read files and pictures, and never changed the project. See [the Codex reports](#the-codex-reports-point-by-point) |

Claude worked through **Claude Code**. It wrote scripts, ran them, looked at the result as pictures and numbers, and fixed them. It never used the owner's mouse or keyboard for building.

### The ones that ran on the laptop

They looked at photos for the [building factory](#real-buildings-from-photos). They are free and need no internet once they are downloaded.

| Model | Job |
| :--- | :--- |
| **SAM 3** (Meta) | Traces windows, doors, pillars, signs and roofs in a photo |
| **Depth Anything 3** | Finds how far away things are, and which lens the photo was taken with |
| **Qwen3-VL 8B** (in llama.cpp) | Answers short questions about a photo: how many floors, which material, what does the sign say |
| **Grounding DINO** and **SAM 2.1** | Did the same work as SAM 3 in the first test, then SAM 3 replaced them |

### The ones we tried and did not use

| Model | Why not |
| :--- | :--- |
| **Kimi K3.1 Pro** through NVIDIA's free service | It never answered. After about 6 minutes the server gave up with error 504. **Nothing in this project was made by Kimi.** |
| **GLM 5.3 Flash** and **Step 5** through the same service | GLM answered once, after 5 minutes. Step 5 did not answer |
| **Qwen4 35B** on the laptop | Possible, but it was not needed |
| AI that turns a photo directly into a 3D model | Needs more than 8 GB of graphics memory and gives one melted lump instead of clean walls |

### What we learned about working with AI

- **One script per step beats a hundred small clicks.** Every script says at its end what it really did, in numbers.
- **A tool that says "done" is no proof.** Counts, sizes and pictures were read back every time.
- **Numbers before pictures.** 818 km of roads were tested in 17 seconds because nobody had to look at them.
- **Real feedback found more than tests.** The freeze, the open wall and the invisible bridge roof were found by the person who played.
- **Two AIs are better than one.** Codex checked what Claude had built, and it was right about most points.

[Back to top](#mangalore-simulator)

---

## How it is made

```mermaid
flowchart TB
    subgraph Data[Open data]
        O[OpenStreetMap and Overture<br/>roads, houses, places]
        H[Google Open Buildings 2.5D<br/>house heights]
        G[GEDTM30<br/>ground heights]
        T[Meta / WRI<br/>tree heights]
    end
    subgraph Py[Python scripts a1 to a146]
        P1[Ground, roads, houses, trees, signs, routes]
    end
    subgraph Bl[Blender 5.3]
        B1[Home, wall surfaces, cars, people's clothes, building parts]
        B2[Building factory: 184 real buildings]
    end
    subgraph Ue[Unreal Engine 5.9]
        U1[Scripts u0 to u144: surfaces, copies, light, menus]
        U2[C++: traffic, fly camera]
        U3[1,271 city squares]
    end
    Data --> Py --> Ue
    Bl --> Ue
    Ue --> X[Windows game]
    Bl --> F[4K photos]
```

The city was never drawn by hand. Scripts calculate it, Blender makes the things that stand in it, and Unreal puts everything together and draws it.

<details>
<summary><strong>Ground and roads</strong></summary>

**Ground.** 8129 x 8129 height points, one every 1.25 m, over 10.16 km. The free height data has one point every 30 m, so it is made smooth first. Then the river bed, streams and roads are pressed in, and every house gets a flat plot. Heights go from -2.6 to 110 m, and the home stands at 9 m.

**Roads.** There are 12,735 road pieces in the map data, 840 km of them inside the 5 km circle. All road heights are solved together in one calculation, so that junctions meet at the same height, highways stay under about 5 % slope, and lanes may climb up to about 20 %. The road surface is its own mesh in tiles of 400 m, with kerbs, footpaths, middle strips, bridge walls and real holes for potholes. Where a flyover crosses a road, there are two layers.

**Surfaces.** Tar, highway tar, concrete with joints every 4.5 m, paving blocks and red mud. Wheel tracks, patches, cracks, puddles in low spots, and soft banks of red earth at the edges.

**Test.** `u35_sweep.py` pushes a shape as big as a person along every road. 311,051 points on 818 km were tested. 127 were blocked, mostly at places you can walk around.

</details>

<details>
<summary><strong>82,000 houses, and why no two neighbours look the same</strong></summary>

1. The map gives outline, size and height. Rules decide what kind of house it is: old tiled house, concrete house, villa, shop with a home above, apartments, tower, shed and so on.
2. 439 detailed models are the base. Every window, door, wall and roof edge in them has a marked place.
3. `a109_dress_houses.py` dresses each house with parts from a box of 48: window grills, balconies, pipes, wires, AC units, black water tanks, sheet roofs, solar panels. The rules look at the area, how rich it is, and how old the house is.
4. The colour is never the same as next door.
5. Every house always looks the same when you come back, because its position is the seed for all its dice.

Walls use our own surfaces from Blender: 18 kinds in 4096 pixels, made without photos. Dirt sits where it really sits: mould at the top edge, streaks under windows, red dust near the ground.

</details>

<a id="real-buildings-from-photos"></a>

<details>
<summary><strong>Real buildings from photos: the building factory</strong></summary>

<br>

510 real places were collected. 184 building models were made, and because brands have several branches, they now stand at **278 places**: 203 whole buildings and 75 shop fronts.

```mermaid
flowchart LR
    A[Photos, only to look at] --> B[SAM 3 traces the parts]
    A --> C[Depth Anything 3 measures distance]
    A --> D[Qwen3-VL answers short questions]
    M[Map: real width, depth, height, direction] --> E
    B --> E[Plan of the building in metres]
    C --> E
    D --> E
    E --> F[Blender script builds it from a kit of parts]
    F --> G[Picture from the same side as the photo]
    G -->|compare size and colour, up to 3 rounds| E
    G --> H[Into the game, front to the real road]
```

**Version 1** built everything from traced outlines. About 40 % came out badly: wrong photo chosen, wrong size, corner photos that turned into staircases, and one sign with endless invisible letters that crashed the drawing.

**Version 2** works like building blocks. The AI only looks, and a script puts finished parts together. Every building goes one of four ways:

| Way | Buildings | For |
| :--- | ---: | :--- |
| Measured from the photo | 34 | Clear front views |
| Plan written by eye | 61 | Difficult ones |
| Shop table | 64 | Shops and brands |
| Special recipes | 25 | Churches, temples, a mosque gate, the clock tower, bus stands, the harbour, petrol pumps |

A small rain simulation lets virtual drops run down every wall, so the dark streaks are where they would be after many monsoons.

**Honest result:** you can recognise many of them, but they are similar, not exact copies. Where trees hide a building in the photo, that part is guessed. City Centre Mall was built by hand and is still the best one.

</details>

<details>
<summary><strong>Vehicles, people and the player</strong></summary>

**Vehicles.** Free models were taken apart in Blender into paint, canvas, rubber, rims, lamps, seats and glass, and got new surfaces with clear coat, dust and invented KA and KL number plates. Close up, the glass is clear and you see seats and a steering wheel. From 62 m on, a simple dark version takes over.

**People.** Eight invented town people from MetaHuman, with their own clothes, about 5,000 standing or sitting places, umbrellas in rain and more than 13,700 footpath ways. Twelve walkers are always kept somewhere near you, and they get a new way when you can't see them.

**The player.** A MetaHuman in a dark hoodie. You look through his eyes and see his arms, legs and shadow. The walk is recorded from real people, 1.48 m per second, and steps sound when a foot lands.

</details>

<details>
<summary><strong>Traffic in C++</strong></summary>

`Source/NorthernSkyCity/MGTraffic.cpp`, added on 25 December.

| Part | How |
| :--- | :--- |
| Lanes | 44,064 lanes with 763,203 points, made by `a140_lanes.py`. Everybody keeps left |
| Vehicles | 94 in a pool, 14 kinds: scooters, motorbikes, autos, cars, vans, small trucks, lorries and buses. 18, 52 or 80 drive at once, depending on the setting |
| Where | Always around the camera. New ones appear out of sight, more than 50 m behind you or 170 m in front of you |
| Distance to the next car | Intelligent Driver Model, the same idea that traffic researchers use: 1.2 seconds of headway, 1.6 m gap (1 m for bikes), soft braking |
| Junctions | Wait at the line until the junction is free and there is room behind it. Bigger roads go first |
| People | They stop for you and for the walkers. If you stand in the way too long, they honk |
| Buses | Halt at 45 shelters for 7 to 13 seconds |
| Bikes | Lean into bends, up to 18 degrees |
| Night | Real headlight beams for the 3 nearest vehicles |
| Sound | Engine sound for the 6 nearest, pitch follows the speed |

In the last check, 52 vehicles drove at 5 to 8 m per second. None touched another one, and there was no jam. Because the vehicles are instanced copies, wheels can't turn yet.

</details>

<details>
<summary><strong>Light, weather and the film look</strong></summary>

- **Light is fully live:** Lumen for bounced light and reflections, virtual shadow maps for shadows, no baked light anywhere.
- **Sky:** 13 real sky photos from Poly Haven. The sun is cut out of the photo and replaced by a real light at the same place.
- **Sun and sky:** measured in 66 real street pictures, sunlight is about five times as strong as the light from the sky. The game copies that.
- **Shadows:** the sun is as wide as in real life, so a shadow is sharp at the foot of a pole and soft far away.
- **Lamps:** 84 real lights wander along with you. The nearest ones win, and a lamp fades out before it moves.
- **Rain:** drops near you, ripples in puddles, water on roads. A picture from 100 m above you tells every surface what stands under a roof, so shelters and bridges keep the ground dry.
- **Film look:** a colour table that copies Blender's soft AgX look.

</details>

<details>
<summary><strong>Loading only what is near you</strong></summary>

The city is cut into **1,271 squares of 400 m**. Five times a second the game looks where the camera is.

| Kind of square | What is in it | Drawn up to | Loaded from |
| :--- | :--- | ---: | ---: |
| N (near) | Small things, dress of the houses, solid bodies of the houses | 180 m | 240 m |
| M (middle) | Trees, gates, poles, vehicles | 480 m | 540 m |
| Always there | Houses, far trees, rails, ground, roads | everywhere | always |

A square is dropped 90 m after it is no longer needed. Before this change the game kept **about 546,000 solid bodies** in memory at once, now it is about 5,400 plus the ones near you. The start freeze of 8 to 13 seconds disappeared.

</details>

<details>
<summary><strong>Menus, map and sound</strong></summary>

The menus are Unreal widgets made completely by script (`u86_*.py`): start menu, places, seven settings pages, loading screen, small map and big outline map. Icons, logo and map are our own drawings. 51 settings are saved.

Most sounds were calculated, not recorded: wind, crickets, steps on different ground, rain on roofs, lift bell, engines. Every area has its own mix, for example the sea, the harbour or temple bells.

> Nobody could judge the sound while building, because an AI can't hear. It was only checked that the sounds play.

</details>

### From grey blocks to a photo

The 4K pictures were made in Blender with Cycles, after the game was closed. The game has to fake a lot of light to be fast. Blender follows the light as it bounces, so it looks more real, but one set takes 2.5 to 4.5 minutes instead of 1/60 of a second. For each view there is also a simple grey picture, so you can see the plain models.

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers%20-%20grey.jpg"><img src="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers%20-%20grey.jpg" alt="Plain grey models" width="480" /></a><br>
<strong>Plain grey models</strong><br><sub>This is all geometry.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers.jpg"><img src="./Pictures/Photos%204K/01%20Golden%20evening%20between%20the%20towers.jpg" alt="The finished picture" width="480" /></a><br>
<strong>The finished picture</strong><br><sub>Same view, with surfaces, sky and light.</sub>
</td>
</tr>
</table>

<details>
<summary><strong>All eight grey pictures, and how the photos are made</strong></summary>

<br>

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/02%20Before%20sunrise%20at%20the%20pool%20-%20grey.jpg"><img src="./Pictures/Photos%204K/02%20Before%20sunrise%20at%20the%20pool%20-%20grey.jpg" alt="Before sunrise at the pool" width="480" /></a><br>
<strong>Before sunrise at the pool</strong>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/03%20Pink%20dusk%20-%20towers%20from%20the%20garden%20-%20grey.jpg"><img src="./Pictures/Photos%204K/03%20Pink%20dusk%20-%20towers%20from%20the%20garden%20-%20grey.jpg" alt="Pink dusk" width="480" /></a><br>
<strong>Pink dusk</strong>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/04%20Netravati%20river%20and%20bridges%20-%20grey.jpg"><img src="./Pictures/Photos%204K/04%20Netravati%20river%20and%20bridges%20-%20grey.jpg" alt="Netravati and bridges" width="480" /></a><br>
<strong>Netravati and bridges</strong>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/05%20Pumpwell%20in%20golden%20light%20-%20grey.jpg"><img src="./Pictures/Photos%204K/05%20Pumpwell%20in%20golden%20light%20-%20grey.jpg" alt="Pumpwell" width="480" /></a><br>
<strong>Pumpwell</strong>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/06%20The%20city%20down%20to%20the%20sea%20-%20grey.jpg"><img src="./Pictures/Photos%204K/06%20The%20city%20down%20to%20the%20sea%20-%20grey.jpg" alt="The city down to the sea" width="480" /></a><br>
<strong>The city down to the sea</strong>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/07%20Storm%20clouds%20over%20the%20towers%20-%20grey.jpg"><img src="./Pictures/Photos%204K/07%20Storm%20clouds%20over%20the%20towers%20-%20grey.jpg" alt="Storm clouds" width="480" /></a><br>
<strong>Storm clouds</strong>
</td>
</tr>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Photos%204K/08%20Night%20-%20light%20trails%20to%20the%20towers%20-%20grey.jpg"><img src="./Pictures/Photos%204K/08%20Night%20-%20light%20trails%20to%20the%20towers%20-%20grey.jpg" alt="Night" width="480" /></a><br>
<strong>Night</strong>
</td>
</tr>
</table>

| Part | How |
| :--- | :--- |
| Sky | A real sky photo. The sun in it is measured, cut out and replaced by a lamp with the real width of the sun |
| Air | Haze that gets thicker with distance and warmer towards the sun |
| Camera | 3840 x 2160, Cycles on the graphics card (OptiX), up to 170 samples, noise removed by Open Image Denoise |
| Colours | Blender's AgX look |
| Lamps | Windows, streets, city, rooms and fronts can be set one by one |
| Scripts | `rig.py` (light and camera), `looks.py` (moods), `make.sh` (makes one finished set) |

**Weak spots when you zoom in:** some yellow flowers at the pool, flat leaves on trees that stand close, plain far buildings, and a thin bright line on the horizon in the sea picture.

</details>

[Back to top](#mangalore-simulator)

---

## Speed

Everything was measured on one laptop: Intel Core i7-13700HX, 32 GB memory, NVIDIA RTX 4060 Laptop with 8 GB, screen 2560 x 1600.

| Quality, no limit | Average fps | Slowest 1 % | 95 % of all pictures are faster than |
| :--- | ---: | ---: | ---: |
| Low | 94 | 51 | 13.5 ms |
| Medium | 79 | 51 | 15.2 ms |
| **High (use this)** | **70** | **49** | **16.5 ms** |
| Ultra | 40 | 14 | 27.1 ms |

<sub>Beta of 24 December, before traffic was added. With the limit at 60 on High, it held 60 at 14 of 14 places by day, in the evening, at night and in rain. After traffic was added, a short check of six places on High gave 55 to 60.</sub>

| How it got faster | Fps or time |
| :--- | :--- |
| Home alone, first evening | 67 to 78 fps |
| City after the first night | 62 to 72 fps |
| City with all light and detail, 23 to 24 December | locked at 30, without the lock 45 to 57 |
| First exe | locked at 30, but an 8 to 13 second freeze after the start |
| **Beta** | **70 on High, freeze gone, city loads in 6.4 seconds, 5.7 GB of memory in use** |

<details>
<summary><strong>What the four quality levels do</strong></summary>

| Setting | Low | Medium | High | Ultra |
| :--- | ---: | ---: | ---: | ---: |
| Points calculated per picture | 576,000 | 800,000 | 1,024,000 | 1,350,000 |
| Shadow group | 1 | 2 | 2 | 3 |
| Sun shadow rays | 5 | 7 | 8 | 16 |
| Samples per ray | 3 | 4 | 4 | 6 |
| Bounced light group | 1 | 2 | 2 | 3 |
| Distance of the light probes | 32 | 24 | 16 | 8 |
| Reflection group | 1 | 2 | 2 | 3 |

The picture is calculated smaller and drawn sharp in screen size by Unreal's own upscaler (TSR). From a limit of 60 upwards, the size also adapts by itself when a street is heavy. The values come from the plan of 24 December, and the scripts `u86c_apply.py` have the last word.

</details>

[Back to top](#mangalore-simulator)

---

## Problems and how we fixed them

| Problem | Why it happened | Fix |
| :--- | :--- | :--- |
| **It looked like a cartoon** (22 Dec) | Only 3 of 263 materials used real photos, and fog killed the colours | Real sky, real surfaces, real hills, no heavy fog |
| **The game looked cheap** (23 Dec) | The sun was almost pure orange, and bounced light was too weak | Measured real street photos and copied the ratio of sun to sky |
| **The man seemed to float** | Old recorded steps that did not fit his speed | Unreal's own run, later a recorded real walk at 1.48 m/s |
| **Everything looked like Lego** | Sharp edges on every model | Every own model got small round edges |
| **The graphics card stopped** ("GPU crash", more than 20 times while testing) | Unreal's second culling pass for very detailed models, together with this graphics driver | `r.Nanite.Culling.TwoPass=0`. Before: a stop after 7 to 80 fast jumps. After: 310 jumps in 10 minutes without one |
| **A third of the time per picture was wasted** | The city is wider than Unreal's search grid, and swaying things made all shadows new in every picture | `r.SceneCulling.MaxCellSize` raised, standing things keep their shadows |
| **Freeze of 8 to 13 seconds after the start** | 546,000 things had their own solid body, and Unreal sorted them all in one go | The city was cut into squares, and small things lost their solid body |
| **Highest quality ran hot, 83 °C** | It used cinema settings for light | New, lighter Ultra |
| **Flyovers had spikes at the sides** | The road builder knew only one height per place | Two layers, one for the bridge and one for the road below |
| **White lines jumped sideways in bends** | One direction per triangle | Every corner measured against the real middle line |
| **12,215 crates hung in the air** | They had taken the height of the snack strips above them | A script brings everything down to the ground |
| **Hard black edges beside the roads** | Roads ended in a vertical side | A soft bank of earth along every road |
| **Mud roads showed a grey grid** | One name was used twice in the material | Renamed |
| **An older woman seemed to have a beard** | Loose hair strands drawn in the wrong place | That group of hair is not drawn any more |
| **Torn branches on the trees** | A setting for leaves was also used for wood | Wood and leaves are two separate models now |
| **The first exe closed after 4 seconds** | Two protection settings against the crash did not fit together | One of them is off in the exe |
| **Car windows were black** (about 940 cars) | The glass was exported as black plastic | Real glass, seats and a steering wheel |
| **Factory v1 failed on about 40 % of the buildings** | Wrong photo, wrong size, corner views | Factory v2 with a kit of parts and four ways to build |
| **Pumpwell bridge had no roof from below** | Its surface could only be seen from above | Closed underside, doubled walls moved apart |
| **The home wall was open in three places** | It had been switched off in the very first version | New wall, every end measured |
| **Ten helpers in one browser froze it** | Too many videos at once | Fewer helpers, and image search instead of video |
| **Unreal's cache grew to 92 GB** | Three days of changes | Cleaned with Unreal's own tool, 58 GB came back |

<details>
<summary><strong>The settings that keep the graphics card alive</strong></summary>

They are in `Config/DefaultEngine.ini`. **Leave them in.** If you change one, test with many fast jumps through the city.

```ini
r.Nanite.Culling.TwoPass=0                 ; the real cure
r.Nanite.StaticGeometryInstanceCull=1
r.RDG.AsyncCompute=0
r.Nanite.Streaming.AsyncCompute=0
r.pso.evictiontime=0                       ; keep all drawing programs in memory
r.PSOPrecache.KeepInMemoryUntilUsed=1
D3D12.PSO.KeepUsedPSOsInLowLevelCache=1
D3D12.PSOPrecache.KeepLowLevel=1
r.RHICmd.ParallelTranslate.Enable=0

[ConsoleVariables]
r.PSOPrecache.KeepInMemoryForActiveMaterials=0   ; without this line the exe stops at the start
```

Epic lists a similar fault as UE-230827. A newer graphics driver may also help.

</details>

[Back to top](#mangalore-simulator)

---

## The Codex reports, point by point

A second AI, OpenAI Codex, checked the project five times. It looked at pictures, code and data, and wrote down what still broke the illusion. It never changed anything itself. Claude then checked each report against the real files and decided together with the owner what to build.

| Report | Date | About |
| :--- | :--- | :--- |
| 1. Realism and gameplay audit, with a research appendix | 24 Dec, night | People, lamps, cars, walking, night |
| 2. What still breaks the illusion | 24 Dec, evening | The bus stop, shops, night at Pumpwell, landmarks |
| 3. Performance plan | 24 Dec, evening | Freeze, loading, quality levels |
| 4. A city in motion | 25 Dec | Traffic, people, animals, wind, free camera |
| 5. Mangaluru at eye level | 25 Dec | Glass, building surfaces, roads, wind |

### Result

| Report | Points | ✅ Done | 🟡 Partly | ❌ Not done | ➖ Left out |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1. Realism and gameplay audit | 20 | 10 | 8 | 2 | 0 |
| 2. What still breaks the illusion | 13 | 4 | 2 | 6 | 1 |
| 3. Performance plan | 13 | 9 | 0 | 2 | 2 |
| 4. A city in motion | 26 | 18 | 1 | 7 | 0 |
| 5. Mangaluru at eye level | 19 | 10 | 2 | 6 | 1 |
| **All together** | **91** | **51** | **13** | **23** | **4** |

**51 of 91 points are done and 13 partly.** 23 are still open, and 4 were left out on purpose.

✅ done · 🟡 partly · ❌ not done · ➖ left out on purpose

<details>
<summary><strong>Report 1. Realism and gameplay audit: 10 done, 8 partly, 2 not done</strong></summary>

| | Point | What happened |
| :---: | :--- | :--- |
| ✅ | Stop the graphics card crashes | Cured by one setting. 310 fast jumps in 10 minutes, and 155 in the finished city, without a stop |
| 🟡 | Even pictures without single slow ones | The big freezes are gone. In hard tests there are still single slow pictures |
| ✅ | Walkers who turn back for no reason (35 of 66 ways) | 0 left, Codex confirmed it in report 2 |
| 🟡 | Walkers who pass through standing people (13) | Much better, a few places are left |
| ✅ | A lamp, its light and its glow must belong together | All three are set by the mood |
| ✅ | The nearest lamps must win | 84 real lights, nearest first. They fade out before they move |
| ✅ | Light on the Pumpwell flyover | Lamps on the bridge and under it |
| ✅ | Night: dark gaps between pools of light | Darker nights, toned down once more for the beta |
| ✅ | Keep brightness and film look apart | Every mood has its own measured numbers |
| 🟡 | A walk with weight: real speed, start, stop | Recorded walk, start and stop. Whether the feet slide was never measured |
| ❌ | Faces that blink and look at you | Not done |
| ✅ | Build one good auto rickshaw | Whole original model with real parts |
| 🟡 | Glass you can look through, with an inside | Most vehicles. Lorry and JCB are still dark |
| ✅ | A first piece of moving traffic | Built for the whole city on 25 December |
| 🟡 | A bus stop where something happens | Buses halt there. Nobody gets on |
| 🟡 | Dirt, drains and broken edges where they belong | Tyre marks, cracks, earth banks, damp walls. Few drains and driveways |
| 🟡 | Rain: dry under roofs, people look for shelter | Dry roofs and umbrellas, but nobody walks to a shelter |
| 🟡 | Sounds that fit the place | Own mix per area, but calculated and not recorded |
| ✅ | Try more sharpness when there is time to spare | Solved with four quality levels and automatic size |
| ❌ | Check the search for doors and lifts in every picture | It still runs all the time. It never showed up as a problem |

</details>

<details>
<summary><strong>Report 2. What still breaks the illusion: 4 done, 2 partly, 6 not done</strong></summary>

| | Point | What happened |
| :---: | :--- | :--- |
| ✅ | The 8 to 13 second freeze after the start | Gone since the beta |
| ✅ | Tests must report the slowest picture of the whole run | Done |
| ❌ | One complete scene at a bus stop | Not done |
| ❌ | Different ways to stand, better hands and cloth | Not done |
| ❌ | Use the different body heights | They are calculated but not used |
| ✅ | Shop shelves too bright at night | Their own glow was cut in half |
| ➖ | Weaker lamps in front of shops | Not needed any more after the shelves were fixed |
| ❌ | Goods must fit the shop sign | Not done |
| ✅ | The Cars setting also moved dogs and dishes | Only vehicles are changed now |
| ❌ | People with umbrellas stand inside stools | Not done |
| 🟡 | Famous buildings need their own front | 278 places have one. The State Bank bus stand is still wrong |
| ❌ | Real shapes for the BR-V and the Kwid | No free model was found for the BR-V |
| 🟡 | Strange colour and edge at the flyover | Bridge closed from below, doubled walls moved apart |

</details>

<details>
<summary><strong>Report 3. Performance plan: 9 done, 0 partly, 2 not done</strong></summary>

| | Point | What happened |
| :---: | :--- | :--- |
| ✅ | Finish loading the city in squares | 1,271 squares |
| ✅ | Try again when a square did not load | Done |
| ✅ | New squares must get your settings | Done |
| ✅ | Far fewer solid bodies | From about 546,000 to about 5,400 plus the near ones |
| ✅ | 60 as the standard limit, more to choose | 30 to 240, or no limit |
| ✅ | Lighter High and Ultra | Done |
| ✅ | Adapt the picture size when it gets heavy | From a limit of 60 upwards |
| ✅ | Measure the real exe without a limit | 94, 79, 70 and 40 fps |
| ✅ | A steady 60 on High | 14 of 14 places in the beta, 55 to 60 after traffic was added |
| ➖ | Separate start files with other settings | The values went into the normal menu instead |
| ➖ | NVIDIA DLSS | Its plugin for Unreal 5.9 was only a beta that should not be shipped |
| ❌ | Look for short stops when something is seen for the first time | Not done |
| ❌ | A long play test, a cold start | Not done |

</details>

<details>
<summary><strong>Report 4. A city in motion: 18 done, 1 partly, 7 not done</strong></summary>

| | Point | What happened |
| :---: | :--- | :--- |
| ✅ | F6: free camera that leaves the body | C++, tested with a flight and a return |
| ✅ | F7: hide everything on the screen | Done |
| ✅ | The city must load around the camera, not the body | Done |
| ✅ | Come back safely to the same place | With a short black picture when you were far away |
| ❌ | Extra options for the camera (lens, glide) | Only the speed can be changed |
| ✅ | A network of lanes made from the real roads | 44,064 lanes |
| ✅ | Smooth braking behind others | Intelligent Driver Model, as suggested |
| ✅ | Rules at junctions | Done |
| ✅ | Vehicles stop for people | And they honk after a while |
| ✅ | A local mix of vehicles with drivers | 14 kinds, most of them scooters, bikes and autos |
| ❌ | Wheels that turn, steering, brake lights | Not done |
| ✅ | Buses halt at the shelters | 45 of them |
| ❌ | Doors, passengers who get on and off | Not done |
| ✅ | Headlights that light the road | For the 3 nearest vehicles |
| ✅ | Engine sounds that come and go | For the 6 nearest |
| ❌ | More moving people (48 as a start) | Still 12 walkers near you, plus standing people who move |
| ❌ | People with a purpose: buy, carry, cross, talk | Not done |
| 🟡 | One cow with a real skeleton | All cows, dogs, cats and hens move head and tail, but have no skeleton |
| ✅ | Wind you can see in both kinds of palms | Done |
| ✅ | Cloth held at the top and free at the bottom | Done |
| ✅ | Really no wind when the slider is at zero | Done |
| ✅ | Roofs stay dry when streets are set to dry | Done |
| ✅ | Day and night sounds change at the right moment | Done |
| ✅ | A real 1920 x 1080 choice | Done |
| ❌ | A daily rhythm: morning market, quiet late evening | Not done |
| ❌ | Long measured runs and film clips | Only a short check was made |

</details>

<details>
<summary><strong>Report 5. Mangaluru at eye level: 10 done, 2 partly, 6 not done</strong></summary>

| | Point | What happened |
| :---: | :--- | :--- |
| ✅ | Honda City: black plastic instead of glass | About 790 cars, with seats and a steering wheel |
| ✅ | The same fault at the Ambassador | About 150 cars |
| ❌ | Glass for lorry and JCB | Not done |
| ✅ | Six surfaces had lost their shine map | They were on 276 of 278 real buildings |
| ✅ | Dust must make car paint duller | Done |
| ✅ | Far car windows are plain black | They show a hint of the cabin now |
| ✅ | Near and far glass overlapped | Both change at 62 m |
| 🟡 | Headlamps that look like lamps when they are off | Pressed glass over a mirror, but no real bulb or housing |
| ❌ | Separate metal for real chrome | Not done |
| ❌ | Compare four reflection settings | Not done |
| ✅ | Plain walls need fine grain | Done |
| ✅ | One room per window, not one per half window | Done |
| ❌ | Better glass roles for the malls | Not done |
| ✅ | Concrete roads: joints, wheel tracks, patches | Done |
| 🟡 | A paved way from the road to every real building | 221 of 278. 39 have no road in front, 14 stand at the road, 4 were odd |
| ✅ | No grass on these ways | Done |
| ❌ | Damp stains and real road repairs as extra layers | Not done |
| ❌ | A tour of 144 pictures to judge every direction | Not done |
| ➖ | AI tools that make old pictures sharper | Optional idea, not needed |

</details>

<sub>How this list was made: every point was compared with the scripts, the build notes and the test results. Points that were only advice on how to measure are left out. Things that move, like wind, animals and buses at a stop, were built and checked in still pictures, but nobody has confirmed them in motion yet.</sub>

[Back to top](#mangalore-simulator)

---

## Known bugs and what is still open

### Things that are wrong

- **The entrance road of NorthernSky City meets the highway about 40 m too far south.**
- **The petrol pump beside the entrance** has the right company but not its real look.
- **The State Bank bus stand** is one solid block and stands partly on a side road. The real one has long rows for buses.
- **Some people stand inside each other**, and some with umbrellas stand inside a stool.
- **Lorry and JCB** have dark windows with nothing inside.
- **Shop shelves don't match the sign.** A tailor can have a fridge with snacks.
- **All standing people are equally tall.** The sizes are calculated, but not used.
- **Small steps** where side roads meet the old highway in the south.
- 36 real places were only roughly located, 9 were not found, and 66 lie outside the 5 km.

### Things that are missing

- Wheels that turn, steering and brake lights
- Bus doors, and people who get on and off
- People who do something: shop, cross the road, wait for someone
- Animals with a real skeleton. Now they only nod, look around and swing their tail
- More real buildings. **This matters most if somebody should recognise a street**
- Real sound recordings
- The Honda BR-V and the Renault Kwid as real models
- A gamepad test and a long play test of an hour or more

### If the project ever goes on, this would be a good order

1. Entrance road, petrol pump and State Bank bus stand
2. One street with only real buildings, for example Pumpwell to Kankanady
3. Turning wheels and one complete bus stop with passengers
4. Shops whose goods fit the sign
5. People of different height, nobody inside somebody else
6. Real sounds

> [!WARNING]
> **The complete game was never built again from the cleaned folder.** After the move, the C++ code compiled and the city opened without a window. Then Unreal was removed from the laptop. Building should work, but plan some time for small repairs, mostly wrong folder paths.

[Back to top](#mangalore-simulator)

---

## Packing it, and the fun we had

The whole project had to fit into a private cloud drive. It went from 61 GB to one file of **11.7 GB**.

| Step | Size |
| :--- | ---: |
| Everything in one folder, with the finished game | 61 GB |
| Without the finished game, raw city data, unused models, old copies and temporary files | 16.75 GB |
| **Packed into one file** | **11.7 GB** |
| Unpacked again, it needs | about 21 GB |

### The windows we built just for fun

Packing is boring to watch. So while it was running, we built **three PowerShell windows, simply so that nobody gets bored during the compression.** The game doesn't need them. But the numbers in them are real: percent, GB, bytes, workers, CPU, memory and graphics card, straight from the running job. Only the time left is an estimate.

**1. The normal one.** One bar for every worker.

<p align="center"><a href="./Pictures/Packing%20Fun/Packing%20window%201%20-%20all%20workers.png"><img src="./Pictures/Packing%20Fun/Packing%20window%201%20-%20all%20workers.png" alt="The first window, with one bar for every worker" width="820" /></a></p>

**2. The science fiction one.** *"Make it feel like Jarvis."* Spinning rings, a glowing core and 12 worker segments. The words "quantum" and "neural" are only decoration.

<p align="center"><a href="./Pictures/Packing%20Fun/Packing%20window%202%20-%20sci-fi%20core.png"><img src="./Pictures/Packing%20Fun/Packing%20window%202%20-%20sci-fi%20core.png" alt="The science fiction window at 69 percent" width="820" /></a></p>

**3. The 8-bit factory.** *"It should feel like real workers are working."* Every little worker is one real 7-Zip worker. When there is nothing left for one of them, he takes a break.

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Packing%20Fun/Packing%20window%203%20-%208-bit%20factory%2C%20quality%20check.png"><img src="./Pictures/Packing%20Fun/Packing%20window%203%20-%208-bit%20factory%2C%20quality%20check.png" alt="Quality check" width="480" /></a><br>
<strong>Quality check</strong><br><sub>One worker tests the skies, the others are on a break.</sub>
</td>
<td width="50%" align="center" valign="top">
<a href="./Pictures/Packing%20Fun/Packing%20window%203%20-%208-bit%20factory%2C%20finished.png"><img src="./Pictures/Packing%20Fun/Packing%20window%203%20-%208-bit%20factory%2C%20finished.png" alt="Finished" width="480" /></a><br>
<strong>Finished</strong><br><sub>Confetti, and one single file.</sub>
</td>
</tr>
</table>

### How the packing worked

```mermaid
flowchart LR
    A[17,150 files] --> B[Sorted by type and size<br/>and cut into 38 parts]
    B --> C[Up to 12 workers<br/>7-Zip, strongest setting]
    C --> D[Joined into one normal .7z file]
    D --> E[Every file unpacked again<br/>and compared with the original]
```

The first try used one worker with a very big memory. It was the strongest way, but slow, and only about 20 % of the processor was busy. It would have needed about 45 minutes. Then the work was split, and everything was finished in 17 minutes, 5 of them for the test. That cost a little size, maybe 0.2 GB. 7-Zip can't use the graphics card.

| What | Files | Before | Packed | How |
| :--- | ---: | ---: | ---: | :--- |
| Skies | 9 | 914 MB | 297 MB | PPMd, order 5 |
| Blender models | 434 | 2,713 MB | 661 MB | Opened first, then LZMA2 with 192 to 256 MB memory |
| City map | 1,276 | 1,357 MB | 361 MB | LZMA2, tuned for lists of positions |
| Pictures and small files | 4,147 | 1,111 MB | 1,001 MB | LZMA2 |
| Game files | 11,284 | 11,052 MB | 9,676 MB | LZMA2. Already compressed inside, so there was little to win |

**The trick with the Blender files.** Most .blend files are already packed inside, and packed things can't be packed again well. So they were opened first, in a copy. That made them four times smaller in the end. After unpacking they are bigger on the disk than before, but Blender opens them in the same way.

**The test.** All 17,150 files were unpacked once and compared with the originals by size and checksum. Every one was the same. This README, its top picture and the four pictures of the windows were added to the finished file afterwards.

| The finished file | |
| :--- | :--- |
| Name | `Mangalore simulator.7z` |
| Size | 12,580,311,437 bytes |
| Files inside | 17,156 |
| SHA-256 | `d3001f53f28b0abbaeaba4cf9d52d5c915fb9bc7de65a4061c258c918e04bd52` |

After downloading it, you can check it in PowerShell. The long number must be the same:

```powershell
Get-FileHash "Mangalore simulator.7z" -Algorithm SHA256
```

[Back to top](#mangalore-simulator)

---

## Build the game again

> [!NOTE]
> You need the packed project `Mangalore simulator.7z` for this. It is in the project owner's cloud drive. This repository alone is not enough.

### What you need

| What | Version | Why |
| :--- | :--- | :--- |
| Windows | 11, 64 bit | |
| Unreal Engine | **5.9** (built with 5.9.0) | Opens and builds the project. Other versions may change or break things |
| Visual Studio Build Tools 2022 | "Desktop development with C++" and the Windows 11 SDK (26100 was used) | The traffic and the fly camera are C++ |
| Python | 3.12 or newer | Runs the build scripts |
| 7-Zip | 23 or newer (26.06 was used) | Unpacks the file |
| Blender | 5.3 | Only for changing models or making pictures |
| Memory | 32 GB | The editor with the open city needs about 30 GB while playing |
| Graphics card | 8 GB, DirectX 12 | An RTX 4060 laptop was used |
| Free disk space | about 21 GB for the project, 60 GB more for Unreal's cache and the build | |

### Step 1: unpack

1. Right-click `Mangalore simulator.7z`, **7-Zip, Extract Here**. It needs about 21 GB.
2. Put the folder where you want to keep it. A short path is best, for example `C:\Mangalore simulator`.
3. Keep `Game Project`, `Blender Models` and `Pictures` together and don't rename them. They use each other.

To check the file first:

```powershell
& "C:\Program Files\7-Zip\7z.exe" t "Mangalore simulator.7z"
```

At the end it must say `Everything is Ok`. The skies are slow to unpack, so give it about ten minutes.

### Step 2: open the project

1. Double-click `Game Project\NorthernSkyCity\NorthernSkyCity.uproject`.
2. Unreal asks to build missing parts (`NorthernSkyCity`). Click **Yes**.
3. The first start takes long, because Unreal prepares every surface again. An hour or more is possible.
4. The levels are in `Content\Mangalore\Maps`. **Menu** is the start screen, **Mangalore** is the city. The home alone is in `Content\NorthernSky\Maps`.

Close other big programs before you press Play in the city.

### Step 3: correct the folder paths

The scripts still contain the folders of the first laptop. Open these files in a text editor and correct the paths:

| File, in `Game Project\NorthernSkyCity` | What to change |
| :--- | :--- |
| `Tools\Package\build_exe.py` | `P` (this project), `UE` (Unreal's `Engine` folder), `WORK` (a folder for temporary files) |
| `Tools\Package\finish_exe.py`, `check_exe.py`, `bench_exe.py` | The same folders, where they appear |
| `PLAY MANGALORE.cmd`, `PLAY ONLY NORTHERNSKY.cmd` | `UE` (path to `UnrealEditor.exe`) |

### Step 4: build

Open PowerShell inside `Game Project\NorthernSkyCity`. Run both commands **in the same window**, because the second one must know the same folder:

```powershell
$env:NSC_OUT = 'D:\Mangalore_New'
python Tools\Package\build_exe.py
```

```powershell
python Tools\Package\finish_exe.py
```

`finish_exe.py` also deletes the folder for temporary files (`D:\NorthernSkyCity_BuildFiles`), so don't keep anything of your own in there.

| Script | What it does |
| :--- | :--- |
| `build_exe.py` | Compiles the C++ code, prepares all maps and surfaces, and packs everything. Double-click `BUILD PROGRESS.cmd` to see the percent. If it stops, read `Tools\Package\error_note.txt` |
| `check_exe.py` | Optional. Starts the test version without a window, visits places, takes pictures and measures speed |
| `finish_exe.py` | Removes the test version and names the start file `Mangalore.exe` |

On the first laptop, a build took 3 to 5 minutes, because Unreal had most things ready. The first build on a new computer takes much longer. The game needs about 7 GB, and `WORK` about the same again.

You can also use Unreal's own way: **Platforms, Windows, Package Project**, with `Shipping`.

### Step 5: play

Start `Mangalore.exe` in the `Windows` folder. Windows may warn about an unknown publisher, because the file is not signed. Set the quality to **High**.

Without building, `PLAY MANGALORE.cmd` starts the game through Unreal. That needs about 20 GB of memory.

[Back to top](#mangalore-simulator)

---

## Change something later

| I want to ... | Where | Good to know |
| :--- | :--- | :--- |
| Change a mood | `Tools/Mangalore/build/moods.py`, then `u100_moods.py` in Unreal | One row of numbers per mood |
| More or fewer vehicles | `MGTraffic.cpp`, the line with `18`, `52` and `80` | More than 94 also needs bigger counts in `c4_life.py` |
| Change menus | `u86_*.py` | The widgets can also be edited by hand in Unreal |
| Move or exchange a building | In the level, or `Factory/game/r4_place.py` | |
| Build a new real building | `Mangalore Real Places/Factory/kit` | `factory2.py <id> again` builds one of them again |
| Make a new 4K picture | `Blender Models/NorthernSky_Photos.blend`, scripts in `scripts/photos` | |
| Change your home | Unreal, `Content/NorthernSky`, or the Blender files | |

> [!IMPORTANT]
> **The scripts can't calculate the whole city again.** To save 18 GB, the raw map data in `SourceFiles` was deleted on 25 December 2026. Everything they made is still in the Unreal project and can be changed there. To run the city scripts again, the open map data must be downloaded again, and the results could differ a little.

<details>
<summary><strong>How the scripts are named</strong></summary>

| Name | What it is |
| :--- | :--- |
| `a1` to `a146` | Calculate things with normal Python: roads, houses, trees, people, lanes |
| `b1` to `b3` | Surfaces and shop goods |
| `u0` to `u144` | Run inside Unreal: bring things in, make surfaces, place copies |
| `c1` to `c4` | Run in Unreal without a window: read the city, make the squares, add traffic |
| `g1` to `g9` | Tests in the running game |
| `Tools/Package` | Build, check and finish the exe |
| `Tools/Build` | The home of 22 December |

Some rules that saved us hours:

- Restart Unreal between big imports. It keeps everything in memory.
- After changing surfaces, look for `Failed to compile Material` in the log. The script itself says nothing.
- After importing glass, run `u129_exe_materials.py`. Glass must not be a Nanite mesh, and only the exe shows this mistake.
- Never let two scripts change the city at the same time.
- After changing any list of things: first the squares (`squares.sh`), then `c2_city_squares.py`, then `c4_life.py`.
- A measured number is proof, and the word "done" is not.

</details>

[Back to top](#mangalore-simulator)

---

## Troubleshooting

| What you see | What to do |
| :--- | :--- |
| Unreal says modules are missing or built with another version | Click **Yes** to build them. If it fails, install the Build Tools with C++ and the Windows SDK |
| The project was made with another engine version | Use 5.9. Before trying a newer one, make a copy |
| The first start seems to hang | It prepares thousands of surfaces. Look at the counter at the bottom right |
| Unreal closes, or the PC gets very slow | Memory is full. Close other programs. The city needs about 30 GB in the editor |
| "GPU crashed" or "D3D device lost" | Check that the [settings above](#problems-and-how-we-fixed-them) are still in `DefaultEngine.ini`, and update the graphics driver |
| The exe closes after a few seconds | `r.PSOPrecache.KeepInMemoryForActiveMaterials=0` must be in `[ConsoleVariables]` |
| The game stutters | Quality **High**, not Ultra |
| Parts of the city are missing in the exe | Every square must be listed in `DefaultEditor.ini` under `[AlwaysCookMaps]` |
| Black car windows after an import | Run `u129_exe_materials.py` in the open editor |
| Pink surfaces in Blender | A picture is missing. Some sign pictures of the real buildings were lost in a clean-up on 24 December. In the game they are fine |
| Blender can't find pictures | Keep the folders inside `Blender Models` where they are |

[Back to top](#mangalore-simulator)

---

## What is in which folder

```text
.
├── README.md                             this document
│
├── Game Code/
│   ├── NorthernSkyCity.uproject          the project file
│   ├── Source/                           C++: MGTraffic (traffic), MGFlyCam (fly camera)
│   ├── Config/                           settings, also the ones against the crash
│   └── Tools/
│       ├── Mangalore/                    scripts that made the city
│       │   └── build/                    a = calculate, u = bring into Unreal, c = city without a window
│       ├── Build/                        scripts that made the home
│       └── Package/                      builds and checks the exe
│
├── Blender Scripts/
│   ├── scripts/                          models, walls, towers, photos/ = the 4K pictures
│   └── Real Buildings Factory/           makes buildings from photos and a kit of parts
│
└── Pictures/
    ├── Photos 4K/                        8 sets, each in colour and grey
    ├── Game Screenshots/                 63 pictures, the numbers show the order
    ├── Older Renders/                    10 of the first Blender pictures
    ├── Packing Fun/                      4 pictures of the packing windows
    └── Model and picture side by side.jpg   the top picture of this file
```

In all copied files the folder of the first computer reads `YOUR-NAME`. Replace it with your own.

**Not in here, but in the packed file:** `Content` (the city, 12.1 GB), all Blender files and models, map data, and the working notes.

[Back to top](#mangalore-simulator)

---

## Why the game itself is not public

This repository has only the code, the scripts and pictures. The finished game, the city and the 3D models are not published, because these points are not solved yet. No shop, hospital or company shown in the pictures has anything to do with this project.

- **Names and logos.** Real shop, hospital and company names are in the city. They belong to their owners.
- **Free doesn't always mean free to pass on.** Models from BlenderKit may be used inside a game, but the files themselves may not be given away.
- **Credits are a must** for all models marked CC BY in the lists below, and for the map data.
- **MetaHuman** people may only be used with Unreal Engine and may not be used to train AI.
- **"NoAI" models.** Some makers don't want their models to be used with AI. From the third day on, every page was checked and such models were left out. Two early ones were placed before we saw the mark: the **Tata Nano** by BumpkinCZ and the **Classic Plastic Chairs** by topfrank2013. The Nano no longer drives or parks in the city, but files of both are still in the project. Take them out before publishing.
- **Map rules.** India has its own rules for exact maps. Read them before publishing.

[Back to top](#mangalore-simulator)

---

## Credits and licences

Thank you to everybody who shares their work for free. Without them this city would be empty.

| For | Source | Licence |
| :--- | :--- | :--- |
| Roads, places, names | **OpenStreetMap contributors** | ODbL |
| Houses, places | **Overture Maps Foundation** | ODbL and others |
| House outlines and heights | **Google Open Buildings** and **2.5D Temporal** | CC BY 4.0 |
| Ground heights | **GEDTM30** | CC BY 4.0 |
| Mountains and far land | NASA SRTM, Copernicus DEM, Sentinel-2 | free with credit |
| Tree heights | **Meta and World Resources Institute** | CC BY 4.0 |
| Skies, surfaces, plants, building parts | **Poly Haven**, **ambientCG** | CC0 |
| Vehicles, animals, many small things | **Sketchfab** makers, see the lists | mostly CC BY 4.0 |
| Many models and parts | **BlenderKit** makers, see the lists | Royalty Free or CC0 |
| People | **Epic MetaHuman** | Unreal Engine licence |
| Recorded walking | **100STYLE** by Ian Mason, Sebastian Starke, Taku Komura (2022) | CC BY 4.0 |
| Recorded walking, first version | **CMU Graphics Lab Motion Capture Database**, mocap.cs.cmu.edu, created with funding from NSF EIA-0196217 | free, raw data may not be sold |
| Engine | **Unreal Engine** by Epic Games. Portions of this software are copyright © The FreeType Project (www.freetype.org) | Epic's licence |
| Local AI | SAM 3 and SAM 2.1 (Meta), Depth Anything 3, Qwen3-VL (Alibaba), Grounding DINO (IDEA Research), llama.cpp | their own licences |

<details>
<summary><strong>List 1: models, skies and parts with maker, licence and link (317 entries)</strong></summary>

### Credits for the free models, textures and skies

Everything here is free to use. For the Sketchfab models the maker must be named (CC Attribution), so keep this list with the project.

#### Poly Haven (CC0, no credit needed) - https://polyhaven.com
Skies, ground, wall, road, wood and cloth textures, grass, shrubs and small plants in `polyhaven`.

#### Sketchfab / Objaverse models (credit needed)
| Folder | Used in the file | Model | Maker | Licence | Link |
|---|---|---|---|---|---|
| auto | yes | Autorikshaw - Indian Tuk Tuk | bhagathartworks | CC Attribution 4.0 | https://sketchfab.com/3d-models/autorikshaw-indian-tuk-tuk-5775d012693741008acff9dad410e92d |
| banana | yes | Banana tree | 1.Quad | CC Attribution | https://sketchfab.com/3d-models/3b658ecad29f4d9a9606dbf8fea7c9bb |
| banana2 | yes | Banana Plant | evolveduk | CC Attribution | https://sketchfab.com/3d-models/85695b82c7ba4b3497a663616cc3bf25 |
| barrels | yes | Pallets and plastic barrels | hgowl22 | CC Attribution | https://sketchfab.com/3d-models/69a8bf23d8d841299045bf2f8001cf84 |
| bicycle | yes | Vintage Bicycle | vlad.neko | CC Attribution | https://sketchfab.com/3d-models/1795f6e907634afda88fdaf45f67b279 |
| boat | no | Fishing boat | Pabooklas | CC Attribution | https://sketchfab.com/3d-models/f4b38ccf5ffb46018aa7931c0e106654 |
| bus | yes | Generic Town Bus | own.guest | CC Attribution | https://sketchfab.com/3d-models/14fe03d792914d51b6c6250b393c44fd |
| chairs | yes | Classic Plastic Chairs (**marked NoAI by the maker, file not in this repository**) | topfrank2013 | CC Attribution | https://sketchfab.com/3d-models/6d139742099d48f195e6774514ccb7ef |
| coconut_palm | no | Coconut Palm | evolveduk | CC Attribution 4.0 | https://sketchfab.com/3d-models/coconut-palm-26e787f2ff2e4c0fb004c3b0210805a3 |
| crates | yes | Low-Poly Fruit Box Assets | Bowen154 | CC Attribution | https://sketchfab.com/3d-models/9c66e47273b14057a1c6a646336cffda |
| duster | yes | 2011 Dacia (Renault) Duster | razor24 | CC Attribution | https://sketchfab.com/3d-models/30bc2e09de66426bb67be72c95fa2476 |
| duster_hq | no | Renault Duster | ANDREO12 | CC Attribution | https://sketchfab.com/3d-models/a253d913f99d4611860e8dd955c476d7 |
| goa_scooter | no | Goa Bike | vslite | CC Attribution | https://sketchfab.com/3d-models/6626b3fab6554d5e8e6f7a0d4b6e22ab |
| honda_city | yes | Honda City RS | howtodrwcars | CC Attribution | https://sketchfab.com/3d-models/1d5a7dc0b3674e779bf88afdd2f4fd46 |
| mango | yes | Mango Tree | stealth86 | CC Attribution | https://sketchfab.com/3d-models/4b186052228d43d8b3fbb63213677de8 |
| mini_truck | yes | Mini-Truck | roy.3dartist | CC Attribution | https://sketchfab.com/3d-models/71e499219de548a7a1be74c237b6a2fb |
| monobloc | no | Monobloc - Plastic Garden Chair | Pyromma-GS | CC Attribution-ShareAlike | https://sketchfab.com/3d-models/261d81ec28d845eba3bb7373768c60c5 |
| nano | yes | Tata Nano (**marked NoAI by the maker, file not in this repository**) | BumpkinCZ | CC Attribution | https://sketchfab.com/3d-models/b40695a12723449dbdc5976700c8f1b6 |
| panipuri | yes | Panipuri Cart (indian appetizers) | Bongblender | CC Attribution | https://sketchfab.com/3d-models/b037fdaefe0546f6b485c16253e9429a |
| scorpio | no | Scorpio (high poly) | Gouravsuthar | CC Attribution | https://sketchfab.com/3d-models/72d817ff5bb5467a9a4af5b8bcec3049 |
| swift | yes | Suzuki Swift | CasacadeOperations | CC Attribution | https://sketchfab.com/3d-models/218c3c0c6afd4d0eb343bd50d8868fd0 |
| tata_truck | yes | TATA TRUCK | @ShreyanshChaurasia_12 | CC Attribution 4.0 | https://sketchfab.com/3d-models/tata-truck-52bb6a5e030c4fde8c3e0ee977447f4f |

#### BlenderKit models (free licence)
| Folder | Used in the file | Model | Maker | Licence | Link |
|---|---|---|---|---|---|
| ac1 | yes | External air conditioner | ALEX SAMUSENKO | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/33d08f67-682e-4f01-b6c5-78abc01a85d3/ |
| ac2 | no | Outdoor Split Air Conditioner | Vavrinec Foltan | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e9331d55-f079-4d03-aa06-3e063ae1f636/ |
| alto | yes | Suzuki Alto - Realistic 3D Car Model | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/81a4efb3-80cc-429b-8d7d-12433d235ccd/ |
| areca1 | no | Palma Areca Catechu | Pandora Land | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bd038d54-d609-43ea-ae49-cba2f39f2c2c/ |
| areca2 | yes | Palma Areca Catechu Medium | Pandora Land | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c9193dc3-7449-47e2-be54-c0f59419e2e5/ |
| audi_q3 | yes | 2020 Audi Q3 Sportback | cgi Moon | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b6b859bd-dc4b-4700-990e-0a95115cffca/ |
| bamboo | no | Potted Bamboo | Ken Xie | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b97a5477-2276-418f-97c0-4e25e8cfd429/ |
| bike_gd | yes | Suzuki GD 110 | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/138473a4-c09a-437f-969f-2a0d471e5334/ |
| bike_red | yes | Heavy Bike | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a3c7e1a4-b837-4ba4-8748-16b3e61e1bea/ |
| bike_rx | yes | Motor Bike | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b2ae0375-fa27-4a27-a87a-a41b068404e0/ |
| bush1 | yes | Abelia grandiflora | Maxtree Sichuan Maishicui Digital Technology Co., Ltd., | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c73f2d87-279f-43fb-b172-6aa78b6463b7/ |
| bush2 | yes | Abelia grandiflora | Maxtree Sichuan Maishicui Digital Technology Co., Ltd., | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/17cff3d0-8f44-4a2a-86f5-adbaacff17c3/ |
| bush3 | yes | Abelia grandiflora | Maxtree Sichuan Maishicui Digital Technology Co., Ltd., | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/5a978ce2-d8ba-4f4f-95f1-824e8d981745/ |
| dish1 | yes | Satellite Dish | ReWork3D ㅤ | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/6b37f81b-3aa1-418d-9754-5f506bb781f7/ |
| dish2 | no | Wall Mounted Satellite Dish | ReWork3D ㅤ | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/c03b1ff4-dde7-4ed4-966c-319382f888c4/ |
| dustbin | yes | Trash bin | Alexander Handjiev | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/29971a13-455e-417a-881f-c6bc14906659/ |
| elec_box | yes | Electricity city box | MapacheDRelease  | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/78dcf1e4-6036-4cf8-a9c2-3ff50a0a870b/ |
| forest1 | yes | Lowpoly Tree (with random season) | Antoine Bagattini | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a9db8538-8b1f-4d15-958b-f1def14f2add/ |
| forest2 | yes | Lowpoly tree (with random season) | Antoine Bagattini | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/be30d9cd-a2b4-46d7-938c-552ea9516ca3/ |
| gate | no | Fence Gates | LOW GO | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/cc604c67-711c-4645-bdd6-4d8655dffdc1/ |
| girl_lilac | yes | Standing Cute Kawaii Girl Colorful | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/cde2481b-ea3c-4ca5-850c-4768d088be61/ |
| girl_sit_blue | yes | Sitting Y2K Girl blue white clothing | melissa L | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/7707410a-6b6c-4616-abd8-87033d560979/ |
| girl_sit_floor | yes | Sitting Survivor Girl Green Top Cowboy | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6fab78ae-a2f9-4d1c-91a3-611019ea2abd/ |
| girl_sit_pink | yes | Sitting girl pink tshirt with jeans | melissa L | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/abe739e5-dd20-46b8-bd17-ac718d1fb874/ |
| girl_white | yes | Standing Cute Girl White Jacket Jeans | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/45a50b10-510c-42c4-bdf0-2f280bac48ba/ |
| grassmix1 | no | Grass mix - plantago and clover  Large area | Adam Krhanek | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/32b4e9f3-5a80-4af5-892d-511aa7333337/ |
| grassmix2 | no | Grass mix - plantago and clover | Adam Krhanek | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/5baa59bb-0949-4202-8781-9cf0052436b2/ |
| grassmix3 | no | Wild Grass with urtica and chamomile Large area | Adam Krhanek | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/09b7889d-06d3-4703-8620-9a36f0040660/ |
| landcruiser | yes | Toyota Land Cruiser 200 | Kentik khudosovtsev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d3613434-6921-4062-b469-441363eba17d/ |
| man_arms | yes | Ju Arms Up Gray Sweater Standing 1 | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/cc591b7d-d22f-41d0-b6e2-39f56e1001c0/ |
| man_bald | yes | Standing Cool Bald Man | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f2589c09-1b1d-4e0c-bdb7-0df4dc7ea97b/ |
| man_jacket | yes | Ju Black Leather Jacket Standing 1 | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/70f6f0d8-3f14-447d-a0c4-b95d8b1dacac/ |
| man_sit | yes | Axel Shitting | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/21005e1c-c5ae-4ffc-9244-217a4c4177b5/ |
| man_sit2 | yes | Axel Sit | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/be584a77-41d3-4c58-9f0a-17bce22d7028/ |
| man_stand | yes | Axel Standing | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/5b716b0c-52df-4847-bfda-1b95de5db765/ |
| man_walk | yes | Axel Blue Hawaii Shirt Walking 1 | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/410dc2b5-840a-4431-ad30-a83baeffd633/ |
| manhole1 | yes | Scan Manhole Cover 11 | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/40b95200-14d3-4980-a4a2-12b4b9f339a8/ |
| manhole2 | yes | Scan Manhole cover | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/4f394a7e-8c9a-4bde-8e2e-e6bb5fd99b47/ |
| manhole3 | no | Scan Old manhole cover | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/f53ce611-2bc2-468f-afe3-989b7497264d/ |
| maple1 | no | European Maple Acer Campreste | Digi Motion Studio by Viet Luan Tran | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4c89fc98-7e5a-4362-9523-dadf6717a9bd/ |
| maple2 | no | European Maple Acer Campreste | Digi Motion Studio by Viet Luan Tran | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e7032d9a-31fe-4a70-b305-3fefab646877/ |
| multistem | no | Multi‑stem Deciduous Tree | Ken Xie | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0282c2fa-b532-4c53-89fc-d889d4f71167/ |
| palm_a | yes | Palm Tree | Jan Hecl | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b549671d-9836-4f62-a269-1a3a85902247/ |
| palm_b | yes | Palm Tree Medium Dense | Amanpreet Bajwa | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/f9c65ca8-8ad7-4b2b-80c1-b3634862da1d/ |
| palm_bent | no | Bent Coconut Palm Tree | Haseeb Ahmed | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4a6c48f7-bad1-4093-ac8a-1d3e6c4abf7e/ |
| pole_power | yes | Concrete Power Pole | ARYON  | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e4403d95-1c6e-419f-a24d-82535e37ec08/ |
| pole_utility | no | Concrete Utility Pole | ARYON  | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/dd1d20a6-3d18-4f79-a92f-3e5aa69263ea/ |
| snakeboat | no | Kerala Snake Boat - Vallam | Anas KA | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/cf4186ba-ff02-4aff-9ca7-d54d406b1f9d/ |
| tank_black | yes | Water Tank | Jon 13 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/07121957-225a-4685-8ead-212187ad83ac/ |
| tank_blue | yes | Water Tank | calisto3d Costa | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c470bd94-5627-4299-8f40-2a5f314b0555/ |
| trash_heap | yes | Trash Heap | PBRPX  | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/40ccb097-6b60-4e06-b699-7ce963ff9bd5/ |
| trashbag1 | yes | Trashbag | Poly Haven  | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/55b37f22-be4c-44f7-9bbd-00c7fbb3f661/ |
| trashbag2 | yes | Trashbag - Full | Grimmotron  | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ab4b38bd-1c19-451f-b41a-6006d957f0f0/ |
| vespa | yes | Piaggio VESPA 125 GTR (1974) scooter | Mesk911  | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0281b953-76d9-4b75-a239-957492987f29/ |
| woman_stand | yes | Standing Survivor Girl Green Top Cowboy | Calvin Serrano | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/aad9b212-d927-468a-8a00-c08081a7eea2/ |

#### Map data
OpenStreetMap contributors (ODbL), Overture Maps, Google Open Buildings (CC BY 4.0), NASA SRTM, Copernicus DEM and Sentinel-2, Meta/WRI canopy height (CC BY 4.0).

#### Made for this project
`signs` (shop boards, hoardings, shelves) are made-up adverts. `lib` and `lib_tex` are cleaned copies of the models above.

Two car models (WagonR and S-Presso by BHP3D) were tested and then removed, because their maker marks them "NoAI".
- Sky: kloppenheim_06_puresky (Poly Haven, CC0), 16K, golden evening of the Mangalore level since 23 Dec 2026

#### People and movement (23 Dec 2026)
- Recorded movements: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, created with funding from NSF EIA-0196217. Free for all uses; the raw data itself may not be resold.
- Player and town people: made with Epic MetaHuman (part of the Unreal Engine licence). All faces are invented. MetaHuman characters may not be used to train artificial intelligence.

#### New free models (24 Dec 2026)
From Sketchfab makers, taken from the open Objaverse library (the Etios was downloaded by the owner). Each maker page was checked for a "NoAI" mark; marked models are not used.

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| TATA 2515 | danieljorge435 | CC BY 4.0 | https://sketchfab.com/models/be4e08a68a0441f8a41619c3abd73a3a | Sketchfab/tata2515 |
| Hindustan Ambassador | rSquare | CC BY 4.0 | https://sketchfab.com/models/a84ef7126b2b43adb7b4b28a4d42e5fb | Sketchfab/ambassador |
| Mini-Truck | roy.gearloft.in | CC BY 4.0 | https://sketchfab.com/models/71e499219de548a7a1be74c237b6a2fb | Sketchfab/minitruck |
| Suzuki Carry Minivan | ProPolyModels | CC BY 4.0 | https://sketchfab.com/models/5c0007c0c6ed4d298b8c80646efa09d2 | Sketchfab/carry |
| pulsar 135 ls | EmanuelRestrepoVelez | CC BY 4.0 | https://sketchfab.com/models/36d04d99171e4d59b540c25d8650dbd5 | Sketchfab/pulsar |
| Dog | Tim0 | CC BY 4.0 | https://sketchfab.com/models/a89b49b3d9c647a8805d8d5287f47f48 | Sketchfab/dog |
| Yellow scooter | Pavlo_Holubov | CC BY 4.0 | https://sketchfab.com/models/77a6c9b31b644a089decc7c7cbe61eb8 | Sketchfab/scooter_y |
| SM Vintage Scooter 01 A | sanchibbo | CC BY 4.0 | https://sketchfab.com/models/91b031e0cc1b438b8c94bcb6e87aa381 | Sketchfab/scooter_v |
| VESPA | sa3d | CC BY 4.0 | https://sketchfab.com/models/bf3699774a564ecb9671146281859b41 | Sketchfab/vespa |
| JCB Backhoe Loader 3CX Tractor | chimeracreations | CC BY 4.0 | https://sketchfab.com/models/5b2d02e1c1c14deba0f9c8d75fff54b6 | Sketchfab/jcb |
| Boi Zebu/ bull Zebu | plinioranhel | CC BY 4.0 | https://sketchfab.com/models/edcd0d2bd8ba4294b49cb9092c21a30e | Sketchfab/zebu |
| Crow | alexanders823 | CC BY 4.0 | https://sketchfab.com/models/d5a9b0df4da3493688b63ce42c8a83e2 | Sketchfab/crow |
| Animated Dog, Shiba Inu | quander | CC BY 4.0 | https://sketchfab.com/models/9abfce885a834399b2c3ccaed51cd474 | Sketchfab/dog_shiba |
| Cow frame test | Nyilonelycompany | CC BY 4.0 | https://sketchfab.com/models/c5782e43dcf442718a25b49bed00f582 | Sketchfab/cow_f |
| An Animated Cat | Evil_Katz | CC BY 4.0 | https://sketchfab.com/models/aec25699660043a29595f9572149d1e8 | Sketchfab/cat |
| Chicken | pooiloui2 | CC BY 4.0 | https://sketchfab.com/models/98830a78e8c54354a7fbe5ca8346fbf9 | Sketchfab/chicken |
| umbrella | kowbassen | CC BY 4.0 | https://sketchfab.com/models/99ab368be9eb474d9db3fa84ae68960e | Sketchfab/umbrella_c |
| LPG Gas Cylinder | lord_hypersonic | CC BY 4.0 | https://sketchfab.com/models/18ca9f4949fa4682a530af2fa29f6191 | Sketchfab/lpg |
| Sack_v2 | thedrone | CC BY 4.0 | https://sketchfab.com/models/74f60f70effb486faf645519b3dae1a9 | Sketchfab/sack |
| Game Ready Fruit & Vegetable Asset Pack | meerschaumdigital | CC BY 4.0 | https://sketchfab.com/models/9846beef2c6b46caadc4a547a4dcd144 | Sketchfab/fruits |
| Rolling Shutter | Origicube | CC BY 4.0 | https://sketchfab.com/models/bd01deecf45d4b429e97c0cb23116f06 | Sketchfab/shutter |
| Fishing boat | Pabooklas | CC BY 4.0 | https://sketchfab.com/models/f4b38ccf5ffb46018aa7931c0e106654 | Sketchfab/boat_b |
| Indian Temples | yanix | CC BY 4.0 | https://sketchfab.com/models/12b72dbe488f4800a080d352c724247f | Sketchfab/temples |
| Trash bags | ostapblendercg | CC BY 4.0 | https://sketchfab.com/models/cd134204748b4e28a9e3494638cc595f | Sketchfab/trashbags |
| Rusty House Satellite Dish | TomasKiniulis | CC BY 4.0 | https://sketchfab.com/models/929f056abe02416da19d7b1aa805d235 | Sketchfab/dish |
| Indian tiffin carrier – dabba | WirtualneMuzeaMalopolski | CC0 | https://sketchfab.com/models/8144158320254adf96afc644e740954a | Sketchfab/tiffin |
| Bhelpuri Shop By Ajay |indian local shop | AJAY.K | CC BY 4.0 | https://sketchfab.com/models/b8449c559da9434fbcdfcfcc92a5a082 | Sketchfab/bhelpuri |
| Panipuri Cart (indian appetizers) | Bongblender | CC BY 4.0 | https://sketchfab.com/models/b037fdaefe0546f6b485c16253e9429a | Sketchfab/panipuri |
| Motorcycle - Custom Bike "JAWA" (LOW-POLY) | kreems | CC BY 4.0 | https://sketchfab.com/models/13771fe558604aedae09b5157029e790 | Sketchfab/jawa |
| Coconut Tree | rodrigogelmi | CC BY 4.0 | https://sketchfab.com/models/2b959f888db340259e0679839cd224e1 | Sketchfab/coco |
| Bicycle | longtail | CC BY 4.0 | https://sketchfab.com/models/25aa85eeba944baea33ce5cde985ca49 | Sketchfab/bic |
| Vintage Bicycle | vlad.neko | CC BY 4.0 | https://sketchfab.com/models/1795f6e907634afda88fdaf45f67b279 | Sketchfab/bic_v |
| Banana Plant | evolveduk | CC BY 4.0 | https://sketchfab.com/models/85695b82c7ba4b3497a663616cc3bf25 | Sketchfab/banana |
| Rooftop Utility Pole | TomasKiniulis | CC BY 4.0 | https://sketchfab.com/models/9ed483258b8b45a898783270a6544286 | Sketchfab/rpole |
| Concrete trash bin | matousekfoto | CC BY 4.0 | https://sketchfab.com/models/8166f60247344c47b9354b6b3730e38d | Sketchfab/cbin |
| SEWING MACHINE FROM INDIA | 3dmodelsmith | CC BY 4.0 | https://sketchfab.com/models/f02a510759254e5584eac643a36f8844 | Sketchfab/sewing |
| Sack_v1 | thedrone | CC BY 4.0 | https://sketchfab.com/models/f783ecf9285e409bb0aca8b4292fe153 | Sketchfab/sack1 |
| Pigeon | kanevsky | CC BY 4.0 | https://sketchfab.com/models/cc14e3b4eab54e21b1e1f665b249f63f | Sketchfab/pigeon |
| South Indian Temple - Modular Kit | rSquare | CC BY 4.0 | https://sketchfab.com/models/25f0176668004faa98ec351e04e58920 | Sketchfab/indtemple |
| Toyota Etios Sedan 2020 | GARAGISTA | CC BY 4.0 | https://sketchfab.com/models/c83906e5609b4475bd37b178a9a269b6 | Sketchfab/etios |
| Autorickshaw 3d model free | iGauravRajput | CC BY 4.0 | https://sketchfab.com/3d-models/autorickshaw-3d-model-free-b6434fe6dd1647af83120763767844a8 | from the owner's zip (3d asssets.zip) |
| OLA Electric Activa | gurnoor singh (nijjarcreative) | CC BY 4.0 | https://sketchfab.com/3d-models/ola-electric-activa-e1f193f3097344df851db30d07332257 | from the owner's zip |
| Indian Bus | Parth | CC BY 4.0 | https://sketchfab.com/3d-models/indian-bus-67b7998f0f3341a8a96655f96adc1a77 | from the owner's zip |

The models were rebuilt in Blender for the game (fewer triangles, own colours, glass, number plates with invented numbers).

#### New movements and skies (24 Dec 2026)
- 100STYLE motion capture data: Ian Mason, Sebastian Starke, Taku Komura (2022), CC BY 4.0. Walks and stances of the people in the streets.
- 13 skies from Poly Haven (CC0); names in SourceFiles/Mangalore/skies.json.

#### Building parts kit (24 Dec 2026)
- Poly Haven (CC0): modular_factory_facade, modular_urban_apartments_facade, modular_fire_escape, modular_industrial_pipes_01, modular_pipes, modular_pipes_plastic_01, modular_metal_gutter, modular_electric_cables, modular_electricity_poles, modular_airduct_circular_01, modular_airduct_rectangular_01, modular_chainlink_fence, modular_street_seating, rollershutter_door, rollershutter_window_01, rollershutter_window_02, rollershutter_window_03, large_iron_gate, gate_latch_01, garden_hose_wall_mounted_01, industrial_wall_lamp, industrial_wall_sconce, industrial_pipe_lamp, industrial_caged_sconce, caged_hanging_light, security_camera_01, security_camera_02, security_light, flood_lights, street_lamp_01, street_lamp_02, power_box_01, utility_box_01, utility_box_02, planter_box_01, planter_box_02, planter_box_03, planter_pot_clay, portable_generator, propane_tank, small_lpg_tank, mounted_fluorescent_lights, television_02, steel_frame_shelves_01, steel_frame_shelves_02, fire_hydrant, korean_fire_extinguisher_01, outdoor_table_chair_set_01, CashRegister_01, modern_ceiling_lamp_01, fire_alarm, ladder_sectioned_01, anti_skid_tiles, asbestos_sheet, asbestos_sheet_02, beige_wall_002, bitumen, blue_plaster_wall, box_profile_metal_sheet, brick_wall_02, brick_wall_10, brushed_concrete, brushed_concrete_03, ceramic_roof_01, checkered_pavement_tiles, concrete_block_wall_02, concrete_panels, concrete_slab_wall, concrete_tile_facade, concrete_wall_001, concrete_wall_004, concrete_wall_007, concrete_wall_009, cracked_concrete_wall, exterior_wall_cladding, exterior_wall_cladding_02, exterior_wall_cladding_03, factory_wall, granite_tile_02, granite_tile_03, granite_tile_04, granite_wall, grey_plaster, grey_plaster_02, grey_plaster_03, grey_roof_tiles, large_sandstone_blocks, long_white_tiles, painted_brick, painted_concrete, painted_concrete_02, patterned_brick_wall, patterned_concrete_wall, patterned_plaster_wall, plastered_stone_wall, plastered_wall, plastered_wall_03, plastered_wall_05, precast_concrete_wall, rectangular_facade_tiles, rectangular_facade_tiles_02, red_brick, red_sandstone_wall, ribbed_concrete_wall, rough_plaster_03, rounded_square_tiled_wall, rusty_metal_grid, rusty_metal_shutter, scuffed_cement, square_tiled_wall, stone_tile_wall, synthetic_wood, terrazzo_tiles, white_plaster_02, white_sandstone_bricks, white_stucco, white_stucco_02, whitewashed_brick, wood_plank_wall, yellow_plaster_02
- ambientCG (CC0, https://ambientcg.com): Tiles143, Tiles010, Concrete034, PaintedPlaster017, MetalPlates006, PaintedMetal004, WoodSiding008, CorrugatedSteel005, Terrazzo005, Facade001, Facade005, Facade006, Facade009, Facade018A, Facade018B, Facade018C, Facade019A, Facade019B, Facade020A, Facade020B, Facade021A, Facade022A, Facade023A, Facade024A, Facade025A, PaintedPlaster001, PaintedPlaster002, PaintedPlaster003, PaintedPlaster004, PaintedPlaster006, PaintedPlaster007, PaintedPlaster008, PaintedPlaster009, PaintedPlaster010, PaintedPlaster011, PaintedPlaster012, PaintedPlaster013, PaintedPlaster014, PaintedPlaster015, PaintedPlaster016, PaintedPlaster018, Plaster001, Plaster002, Plaster003, Plaster004, Plaster007, Concrete031, Concrete036, Concrete042A, Concrete044A, Concrete046, Concrete047A, Concrete048, Concrete049, RoofingTiles006, RoofingTiles012A, RoofingTiles013A, RoofingTiles014A, RoofingTiles015A, CorrugatedSteel007A, CorrugatedSteel008A, CorrugatedSteel009, Granite001A, Granite002A, Granite003A, Granite004A, Granite005A, Granite006A, Granite007A, Marble006, Marble012, Marble016, Marble021, Travertine009, Tiles036, Tiles040, Tiles074, Tiles107, Tiles131, Tiles132A, Tiles133A, Tiles138, Tiles139, Tiles140, Tiles141, Tiles142, Tiles144, Metal009, Metal032, Metal038, Metal046B, Metal048A, Metal049A, Metal055A, Metal063, MetalPlates013, DiamondPlate009, MetalWalkway010, MetalWalkway014, PaintedMetal001, PaintedMetal002, PaintedMetal017, Fence006, Fence007A, Fence008A, Grate001, Grate002, PaintedBricks001, PaintedBricks002, Bricks075A, Bricks097, Bricks104, PavingStones138, PavingStones151, WoodSiding001, WoodSiding009, Leaking001, Leaking003, Leaking004, Leaking005, Leaking008, Leaking012A, Leaking013A, Leaking014A, Leaking015A, Leaking016A, Leaking017A, Leaking018A, Leaking019A, Door001, Door002, Scratches001, Scratches003, Scratches005, SurfaceImperfections001, SurfaceImperfections004, SurfaceImperfections006, SurfaceImperfections007, SurfaceImperfections012, SurfaceImperfections013, Fingerprints001, Fingerprints002, Fingerprints004

BlenderKit parts (free licence; do not pass the raw model files on):
| Folder | Model | Maker | Licence | Link |
|---|---|---|---|---|
| kit_2_panel_sliding_window_7f77 | 2 panel sliding window | Flareworks Studio | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/7f77e8d9-4cb7-40a4-b20e-6a411c2afd0c/ |
| kit_300w_solar_panel_c162 | 300w Solar Panel | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c1629a99-e186-4d46-87e0-04140ef7d8e4/ |
| kit_3_6kw_roof_solar_panels_array_a350 | 3.6kw Roof Solar Panels Array | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a350562c-a3f7-491f-8cc7-902790dc7984/ |
| kit_3_6kw_solar_panels_array_ec11 | 3.6kw Solar Panels Array | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ec11d2d6-681d-4f79-87d7-f3ca002e4421/ |
| kit_3_6kw_solar_panels_structure_1b40 | 3.6kw Solar Panels Structure | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/1b405004-0b39-4b0d-8e4c-18138a27c6b3/ |
| kit_3_panel_curtains_65b2 | 3 panel curtains | antoine f | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/65b214fe-17e2-4c94-ac2c-8e2ed3ac9d3e/ |
| kit_4_panel_sliding_door_fd2a | 4 Panel sliding  door | Flareworks Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/fd2a64f3-c5cd-4a32-b8d0-e08423460d2c/ |
| kit_4_panel_sliding_window_27ac | 4 panel sliding window | Flareworks Studio | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/27ac657e-1bfa-4f2c-8b81-73bfdf98caa1/ |
| kit_6kw_solar_panels_structure_ba80 | 6kw Solar Panels Structure | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ba8093b7-416c-461c-af22-ac311df86b03/ |
| kit_aged_roofing_sheets_33ef | Aged Roofing Sheets | Seatla Morake | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/33efff36-f043-40f7-ab93-3dff3667a402/ |
| kit_air_conditioner_2610 | Air conditioner | Ehab | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/2610f51f-d5a0-4ba2-b33a-49647a16a991/ |
| kit_air_conditioner_outdoor_unit_4078 | Air conditioner outdoor unit | Jp Mamuse | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4078e07f-cceb-41b6-99af-087a359274e3/ |
| kit_air_conditioner_split_midea_1e05 | Air Conditioner Split Midea | 14DENDIK | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/1e05bc05-e54c-4812-9275-b5537dba1f54/ |
| kit_aluminium_pillar_with_lightings_e4b5 | Aluminium Pillar With Lightings | Jetxon H | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e4b5ddc8-d472-47b7-a350-972eadba4ec2/ |
| kit_aluminium_pivoted_window_60x60cm_2933 | Aluminium pivoted window (60x60cm) | Flareworks Studio | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/2933c869-5d57-43d0-bf2b-f55502c1dbdb/ |
| kit_apartment_building_c85f | Apartment Building | Abraham Ballesteros | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c85ffc48-5897-4186-9c3b-81b00058f3c0/ |
| kit_arc_window_114x29x154_930f | Arc Window 114x29x154 | Robert Restu Pambudi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/930f8c8e-bbf4-4e66-8559-657566887d5d/ |
| kit_arch_canopy_6fee | Arch canopy | Abubakr Hamidov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6feea873-3ca9-4987-90b9-a02d782fafcf/ |
| kit_arch_with_a_dome_1d2f | Arch with a dome | Volodymyr Shmorhun | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/1d2fac93-6302-4d61-abd7-f1942e74361d/ |
| kit_atm_6259 | Atm | Dovydas Alytas | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/62590748-5d29-4d96-ae18-4a5d8d0515ac/ |
| kit_automatic_streets_bollard_389e | Automatic Streets Bollard | Jetxon H | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/389ec036-e173-4918-9712-4270cdfb0de3/ |
| kit_awning_e508 | Awning | Fridqeir Haynura | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e5081cb2-609d-4ade-9c19-c44b67c85865/ |
| kit_balcony_door_130x210_a375 | Balcony door 130x210 | Lajos Makra | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a375a0e7-e53e-40f9-bd43-88c8ef8cb83e/ |
| kit_basic_unit_atm_1ee5 | Basic unit ATM | Professor Franco Difilippo | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/1ee54aa1-dd42-4a02-919b-51d25a56773e/ |
| kit_billboard_93c2 | Billboard | Vavrinec Foltan | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/93c280d1-26aa-4659-b61c-dee4c0a5d498/ |
| kit_black_pedestrian_bollard_eaf6 | Black pedestrian bollard | Orlando Ibarra | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/eaf6d257-b3f0-4f75-87e0-7ad9f922be63/ |
| kit_blinds_45x150cm_a2b7 | Blinds 45x150cm | Blender Akademie | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a2b796fb-59d2-4bf6-b964-457b746460d2/ |
| kit_bollard_0842 | Bollard | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/08427cf8-60a9-42ee-9dbe-9f90958bfc7c/ |
| kit_bollard_lighting_62f5 | Bollard lighting | Remon Gabriel | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/62f5b7e9-01cf-4455-a698-c1b8851117b7/ |
| kit_bollard_with_lights_f99b | Bollard with lights | Flareworks Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f99bfc56-b009-41d9-a2ad-d7f3153da2f1/ |
| kit_brazilian_mixed_use_commercial_bui_05bf | Brazilian Mixed-Use Commercial Building | Guinter Ramos | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/05bfae0b-b12d-4e25-8084-4b8fb2035de2/ |
| kit_carved_temple_column_e4ba | Carved Temple Column | Brave Heart | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e4ba1969-8d89-41ba-97b8-835572b0dcd3/ |
| kit_catwalk_stairs_c2ec | Catwalk Stairs | ReWork3D ㅤ | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/c2ec9f25-dbc8-4a7e-abd0-28220e0ef1c5/ |
| kit_ceramic_roof_ef21 | Ceramic Roof | Russo 3D | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ef210972-615e-4c81-96b6-0e9e22b6ae99/ |
| kit_circle_arc_window_108x25x108_0097 | Circle Arc Window 108x25x108 | Robert Restu Pambudi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0097b015-e820-4745-94a1-0cf8005edea9/ |
| kit_classic_art_deco_double_door_ebd2 | Classic Art Deco Double Door | Davide Tirindelli | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/ebd28c5d-dcc8-484f-ad85-a65575c68bd8/ |
| kit_classic_cornice_12f8 | Classic Cornice | Awab Ameer | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/12f82cd7-012e-4304-8491-c07c0bb0ea51/ |
| kit_classic_double_front_door_bdc3 | Classic Double Front Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bdc3c277-2634-44c9-a285-1b45f9687474/ |
| kit_classic_luxury_ceiling_cornice_a473 | Classic Luxury Ceiling Cornice | Awab Ameer | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a4738475-ef72-4fa1-8835-6976b7873b53/ |
| kit_classic_window_52c4 | Classic Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/52c47e3a-074a-408e-aacc-f82e5dbd4c0c/ |
| kit_classical_window_02_6c84 | Classical Window 02 | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6c848299-a2c1-4e37-b463-f2e6fa244e8e/ |
| kit_classical_window_0a11 | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0a115c6e-1b5b-4894-a214-b07b6e7168d2/ |
| kit_classical_window_0b54 | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0b54bdad-f554-48c2-ae86-52a26c0fb76c/ |
| kit_classical_window_4a6b | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4a6b5135-63cc-40d4-b229-72ee93e40126/ |
| kit_classical_window_5ff3 | Classical Window | Patrik | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/5ff3557c-ddd1-4ac6-ad42-5ca8086e2600/ |
| kit_classical_window_6c37 | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6c37e887-dd31-4090-9037-4e0ee0d6c4f4/ |
| kit_classical_window_9a21 | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/9a210261-f846-4d95-8c2e-905f137a1e5b/ |
| kit_classical_window_9d6a | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/9d6add5d-16cd-45da-8f23-ba3b8147a5ce/ |
| kit_classical_window_acce | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/acce1918-9ef3-48de-9bd3-f348e4115e8e/ |
| kit_classical_window_d7ee | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d7ee1f60-024b-4083-af7c-dabb96c31cb3/ |
| kit_classical_window_dd16 | Classical Window | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/dd1632a8-4729-4e97-bccf-fc43ce723b81/ |
| kit_column_02_72a6 | Column-02 | Blender Hood | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/72a666c4-f78d-4ff2-8412-3f93da5a7052/ |
| kit_column_03_5318 | Column-03 | Blender Hood | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/5318f54f-4056-42ad-9adf-7ba2dcd7b83f/ |
| kit_column_classic_stone_bf50 | Column Classic Stone | Abubakr Hamidov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bf505ca1-af56-4866-b476-831485a11df1/ |
| kit_column_e973 | Column | Abubakr Hamidov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e973cb90-3829-40a9-b64d-90652b7fdcfb/ |
| kit_column_marble_a915 | Column marble | Abubakr Hamidov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a9153e85-d29b-42ea-acee-12f3dc6c4077/ |
| kit_commercial_solar_panel_array_3fab | Commercial Solar Panel Array | Vox Quintinious | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3fab805e-24ca-46c3-b89a-d01b5b36cb2e/ |
| kit_concrete_planter_e21b | Concrete Planter | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e21b064b-d455-4ce1-9548-83dc03fe2588/ |
| kit_concrete_stairs_3c61 | Concrete stairs | Paweł Wałasiewicz | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3c61dd9a-f7a2-41ef-afde-88f75d26bec4/ |
| kit_concrete_stairs_steps_7e76 | Concrete Stairs Steps | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/7e761776-fcb8-43ea-918c-d0886ee5b43c/ |
| kit_corbel_cornice_6d7d | Corbel Cornice | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6d7d88ef-0862-4c80-a0c3-0e3169df87d6/ |
| kit_cornice_21c9 | Cornice | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/21c92461-4045-49d1-84f3-daf6c6c52486/ |
| kit_cornice_bee9 | Cornice | 14DENDIK | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bee9eae2-c1c5-4534-8b2d-d470f9be1e3f/ |
| kit_cornice_design_770d | Cornice Design | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/770df456-885a-4b37-924c-27222869bae0/ |
| kit_crown_molding_00e4 | Crown molding | Yuriy Madar | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/00e4b7f2-22cb-441f-8fd0-9a02125f138a/ |
| kit_curtain_d2da | Curtain | Jan Holinka | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/d2da97a1-508b-4900-b774-e6147ca3ebc7/ |
| kit_curtain_parametric_8f38 | Curtain Parametric | Joris LM | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8f38fc13-71f5-40f9-9778-cf27f38a85b0/ |
| kit_curved_glass_window_full_height_7142 | Curved Glass Window (Full Height) | Jetxon H | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/714259ef-ecf8-42d1-9dbc-9254f8168608/ |
| kit_decorative_corner_bracket_a780 | Decorative Corner Bracket | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a7803bef-2187-4129-a900-d59920704f58/ |
| kit_digital_signboard_bf31 | Digital Signboard | Seatla Morake | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bf31e48a-48b7-4d31-86ed-8f019003acc6/ |
| kit_dome_scanned_801c | Dome Scanned | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/801c033e-0e7c-4d50-a944-1bd02eb88fc9/ |
| kit_door_wood_1180 | Door Wood | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/1180da01-462f-4ee4-b580-7f8e79c6211c/ |
| kit_door_wood_2_5798 | Door Wood 2 | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/5798a460-c408-4717-86d4-5f85d42a7518/ |
| kit_double_glass_doors_f4c5 | Double Glass Doors | Ken Xie | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f4c58f90-4022-4ea4-9077-14945b891cb7/ |
| kit_double_hung_window_c77c | Double Hung Window | Rick Van Dyk | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c77ce97e-c986-4f18-905b-4c6e71165451/ |
| kit_elevator_afac | elevator | Hung Ming Chan | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/afacb08d-eef0-4a0d-bd1d-b7cd92f3b509/ |
| kit_entry_door_f59c | Entry Door | Zainab Syed | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f59c01a2-e464-49bc-9b40-5b8b1b69ae6b/ |
| kit_fancy_balcony_rail_filler_6947 | Fancy Balcony Rail Filler | Benjamin Muir-Mills | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6947dfc8-7a6c-4165-81a9-46bb96a9a962/ |
| kit_favela_house_brazilian_8276 | Favela House-Brazilian | Guinter Ramos | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/82764da7-fcff-4129-8efc-bb138c2833cf/ |
| kit_fire_escape_stairs_7d5a | Fire escape stairs | Filip Vítek | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/7d5a1d36-db41-406e-90ac-90186b4a8c3d/ |
| kit_floral_corner_bracket_fc36 | Floral Corner Bracket | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/fc36f107-07b0-44f5-b294-dd89550fbde5/ |
| kit_gas_station_pump_da59 | Gas Station Pump | Talha Shamozai | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/da59a0cc-b6f5-4d0d-af7a-a8f9ffbe99ca/ |
| kit_glass_canopy_fead | Glass canopy | Wojciech Mucha | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/fead21db-d4fd-4b70-8f17-99c4753949bb/ |
| kit_glass_door_shop_fridge_747e | Glass Door-Shop Fridge | Craft Studios | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/747e07c3-aaf4-4049-9bcd-4b01299a3c30/ |
| kit_glass_front_display_case_d7cf | Glass Front Display Case | FriskyTater | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d7cf340f-7a0f-4121-912c-094964ffc960/ |
| kit_glass_metal_door_8158 | Glass Metal Door | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/81588432-f5a5-4c92-9606-a0a8157619c7/ |
| kit_green_rust_glass_door_63a3 | Green rust glass door | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/63a30278-4846-4358-aefa-a5d1ba19bd8b/ |
| kit_highrise_building_40a6 | HighRise Building | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/40a62a10-457b-4f7d-bc10-cab1b4e611e5/ |
| kit_horizon_glow_tower_c06c | Horizon Glow Tower | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c06cd166-3b1b-456a-8b92-c1ca6a2ce227/ |
| kit_horizontal_water_tank_8700_liters_228f | Horizontal Water Tank 8700 Liters | Jon 13 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/228f21dd-9a5b-4e0c-a8b0-1eb1cd2bdc7f/ |
| kit_industrial_pipe_ae88 | Industrial Pipe | CG ASTONISHED | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ae886196-0d5c-44c8-9e75-a000fca63488/ |
| kit_industrial_water_tank_d4b9 | Industrial water tank | Russo 3D | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d4b9b960-e6d1-478c-999e-8f4fc643a747/ |
| kit_mansion_door_1967 | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/196738b4-0f72-4171-8c40-6ad92e8089fd/ |
| kit_mansion_door_6a50 | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6a507c2b-6afe-406b-a318-9107af30c0ad/ |
| kit_mansion_door_7bf7 | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/7bf73aa3-d4d7-43f3-b3a8-773192ed1a79/ |
| kit_mansion_door_a3c0 | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/a3c068bb-be29-4237-bc56-ca7d4235023d/ |
| kit_mansion_door_b67b | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b67b00b7-bf33-44f1-885c-229fb0bc1b67/ |
| kit_mansion_door_d094 | Mansion Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d094d0ce-ff4e-431f-ba83-f5efcc36b2c6/ |
| kit_marble_baluster_48fb | Marble Baluster | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/48fbd9f4-3436-4046-949b-c013a0446f76/ |
| kit_marble_baluster_7489 | Marble Baluster | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/74890c2b-ae38-4956-a767-ec0943e9d775/ |
| kit_marble_baluster_93ab | Marble Baluster | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/93ab2f3d-07e1-409b-83ea-3b954651cbb5/ |
| kit_marble_baluster_bb38 | Marble Baluster | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bb38a2a2-3482-49f1-974f-c5254115ddb0/ |
| kit_marble_baluster_bc3a | Marble Baluster | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bc3ae9e4-03d1-48d4-b382-38a257141910/ |
| kit_marble_balusters_4a05 | Marble Balusters | Samaneh Jeiroodi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4a05d909-94c6-4a66-8389-15def9dc717a/ |
| kit_metal_window_grille_8a27 | Metal Window Grille | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8a27aa3b-92da-4177-8839-d69400c06fbd/ |
| kit_modern_building_05_62fd | Modern Building 05 | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/62fdfda9-d732-41db-8a2c-254bed478c92/ |
| kit_modern_building_with_geometric_for_234a | Modern Building with Geometric form | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/234a8159-b394-435c-8716-96fe4ad9bd1a/ |
| kit_modern_cavetto_ceiling_molding_0804 | Modern Cavetto Ceiling Molding | Awab Ameer | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/08047035-8a9c-48e6-a1ff-1fe37fadd05b/ |
| kit_modern_cavetto_ceiling_molding_bd4a | Modern Cavetto Ceiling Molding | Awab Ameer | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bd4aca42-dab9-487d-888a-b95bbb775695/ |
| kit_modern_church_building_c747 | Modern Church Building | Guinter Ramos | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c747c6e3-65b5-43bd-b921-bb070e870680/ |
| kit_modern_cornices_6514 | Modern cornices | Awab Ameer | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/651495eb-c515-4e36-9c49-f1075967aae7/ |
| kit_modern_glass_building_dd5d | Modern Glass Building | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/dd5d37c8-79e6-4171-81ba-4909aabde32d/ |
| kit_modern_house_e40d | Modern House | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e40d60b4-dd5a-44d7-ba16-44a4560f7b39/ |
| kit_modern_iron_sliding_window_grid_d4a5 | Modern Iron Sliding Window Grid | Elin FL | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d4a54c28-ba43-4b00-895b-d5b2b8339416/ |
| kit_modern_luxury_entrance_6b99 | Modern Luxury Entrance | GoldFish CG | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6b99b218-4477-4c43-aff5-b59174d52788/ |
| kit_modern_metal_canopy_ebd0 | Modern Metal Canopy | Abubakr Hamidov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ebd0697a-ff15-432c-8f88-45ec219b7f35/ |
| kit_modern_sliding_window_grid_e41e | Modern Sliding Window Grid | Elin FL | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e41ed120-e156-45ad-b4ca-8276c3bb7cc2/ |
| kit_modern_wood_sliding_window_grid_55bf | Modern Wood Sliding Window Grid | Elin FL | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/55bf9780-0ba9-47cd-affd-740e742a890b/ |
| kit_office_building_115e | Office Building | Abraham Ballesteros | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/115e332a-c0af-48d6-81e1-7dea0f16e46f/ |
| kit_office_building_b3a0 | Office Building | Abraham Ballesteros | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b3a0f55e-c93a-473f-9ea1-451e92a335bc/ |
| kit_office_building_c6a4 | Office Building | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c6a47672-a6c6-4dae-94b0-456ea5ce98dd/ |
| kit_office_building_c750 | Office Building | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c75076b1-9c21-4853-b283-87ccd375a955/ |
| kit_office_building_e0d3 | Office Building | Abraham Ballesteros | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e0d341bf-9c62-4d28-91e5-c637bad75648/ |
| kit_old_air_conditioner_exterior_unit_82a5 | Old Air conditioner exterior unit | RCT id | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/82a5e776-362a-4b13-855e-09e8643158f3/ |
| kit_old_door_cfb8 | Old Door | Dal Roron | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/cfb80ebc-8527-44b3-9008-012837e917e6/ |
| kit_old_rooftop_59af | Old Rooftop | Giorgi Samukashvili | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/59af79d1-33e6-4fcd-a12f-e01800fe5e2f/ |
| kit_ornate_double_door_8c5a | Ornate Double Door | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8c5ae8c2-e7ff-4f85-960f-28447e77fe66/ |
| kit_outdoor_advertising_billboard_3349 | Outdoor Advertising Billboard | Craft Studios | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/334977a4-d8bc-4405-a5c3-1a9a8924e9de/ |
| kit_parking_bollard_1cb1 | Parking Bollard | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/1cb11d96-90de-4e5e-8c1c-fe3e28745572/ |
| kit_parking_bollard_7c30 | Parking Bollard | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/7c3004c3-4ad1-4add-a640-79c470c838ec/ |
| kit_pillar_side_cornice_abfc | Pillar side cornice | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/abfc719a-0555-4dc4-884a-707f7d4fb9ea/ |
| kit_pivoting_glass_door_e30f | Pivoting Glass Door | Flareworks Studio | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/e30fb9a2-4449-4af1-9de5-00fba03ecbf5/ |
| kit_plastic_door_0d8c | Plastic door | Lajos Makra | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0d8c66e5-53df-4778-b070-ea40743e7ebe/ |
| kit_plastic_entilation_canopy_46e0 | Plastic entilation canopy | Patryk Jerzak | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/46e091dc-4c0c-403b-a4f0-61df5c471107/ |
| kit_procedural_blinds_ffb7 | Procedural Blinds | Bipro Fx | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/ffb7015e-e77f-4d37-8765-210959f4385c/ |
| kit_procedural_suspended_pergola_4a28 | Procedural Suspended Pergola | Diyan Nikolov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4a28f727-3080-4cef-85a3-91893604058c/ |
| kit_pvc_sliding_door_b348 | PVC sliding Door | maikon oribka | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b3488669-4444-4a2f-b447-e6c8671b4d17/ |
| kit_pvc_sliding_door_f917 | PVC sliding Door | maikon oribka | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f9174c19-64cb-4a90-a77f-91c052874901/ |
| kit_radar_signal_receiver_tower_9da8 | Radar & Signal Receiver Tower | CG ASTONISHED | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/9da875b5-8e83-4c56-9bda-24da80c91c0f/ |
| kit_railing_windows_4d5b | Railing Windows | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4d5b2db7-c0bf-40db-9a55-7fe3e279e3de/ |
| kit_restroom_door_96a9 | Restroom Door | Felipe de Melo | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/96a98f5d-684d-4871-865d-4766a736e5c4/ |
| kit_roof_window_8814 | Roof window | Jan Holinka | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/881454b3-a562-425a-abfe-21a98cee1463/ |
| kit_rooftop_tile_115a | Rooftop Tile | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/115ae0c2-89a0-41ff-abc8-ba506860fe6f/ |
| kit_rooftop_vent_01_e448 | Rooftop vent 01 | DV St | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e4485415-7e27-4e53-b5d3-948df038a2ca/ |
| kit_rust_glass_door_550a | Rust glass door | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/550a8462-e5c7-4a90-8c4e-1ea6fcde8a6c/ |
| kit_satellite_antena_8e3c | Satellite antena | pankaj kumar | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8e3ca026-a132-4ae0-8429-303989f54c0c/ |
| kit_scan_door_03_64cb | Scan door 03 | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/64cb286e-414b-4b7f-899b-273fe64e06c3/ |
| kit_scan_old_windows_03_bce0 | Scan Old Windows 03 | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/bce09eb2-87eb-4207-9e87-cd65c291b71b/ |
| kit_security_camera_0305 | Security Camera | sotilrac Asmat | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/030532fb-bd9b-4bc9-8060-d0ec550d0dd3/ |
| kit_security_camera_4032 | Security camera | Ibrohim Toxirov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4032a025-8cfe-4949-86ca-9e2f9f2425c8/ |
| kit_security_camera_9cd4 | Security camera | Joachim Bornemann | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/9cd4849b-a70b-4e7e-8dc1-3721bd26708f/ |
| kit_simple_brazilian_rural_house_5039 | Simple Brazilian Rural House | Guinter Ramos | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/50394a71-2e22-4960-9a58-5a4cfd14025c/ |
| kit_simple_white_double_window_6ef6 | Simple White Double Window | SaTales | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/6ef63e3f-77f9-40dc-be87-9c183bbef8f3/ |
| kit_skylight_b37b | Skylight | Alojis studio Bdl | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/b37b8ad4-46a7-4daa-a498-98d47c5c029f/ |
| kit_skyline_vista_tower_d2c0 | Skyline Vista Tower | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d2c0c0e3-5d8b-4ad6-befb-367c359cebe5/ |
| kit_sliding_multi_pane_window_528a | Sliding multi pane window | Flareworks Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/528a98eb-ebf4-45d4-8806-ef6887721c45/ |
| kit_sliding_window_669d | Sliding window | Felipe de Melo | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/669d0ffb-6518-4546-8781-282fb847c201/ |
| kit_sliding_window_top_bottom_3ad1 | Sliding window top-bottom | Felipe de Melo | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3ad18ef7-227f-4c5f-a3b2-cf4abb7c109b/ |
| kit_solar_panel_d981 | Solar panel | Alojis studio Bdl | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d98185e0-ac07-435a-a158-3024602b2189/ |
| kit_stair_glass_handrail_3da8 | Stair Glass Handrail | Felipe de Melo | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3da8d6e1-3a69-411f-8cfc-b0154c242f11/ |
| kit_stairs_8488 | Stairs | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/8488e5f2-1301-4b78-8122-d88d0cc09b16/ |
| kit_steelframe_semi_circle_bc99 | Steelframe Semi Circle | Yahku le Roux | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bc99db24-361c-4c78-a226-25c286031177/ |
| kit_street_stairs_5d88 | Street Stairs | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/5d88153b-ab62-4cd3-bae8-bfa119bfa796/ |
| kit_street_stairs_b3f5 | Street Stairs | PBRPX | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/b3f56e8b-1adc-4fed-b351-cd2cb5b52bb1/ |
| kit_studio_house_6_e268 | Studio House 6 | Seatla Morake | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e2686c91-ad01-46fe-8b8d-fc8da9dc85eb/ |
| kit_surveillance_camera_pole_43ab | Surveillance camera pole | Kamil Macieja | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/43ab3545-dbc6-44f4-becf-ae44c37af6fd/ |
| kit_suspended_pergola_solid_profile_20db | Suspended Pergola - Solid Profile | Diyan Nikolov | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/20dba931-bae2-4eaf-a8d8-b6e97341b5cb/ |
| kit_urban_pulse_tower_8dd6 | Urban Pulse Tower | Abbos Mirzayev | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8dd6c40e-f7ed-4ba4-9d20-c61995886c2a/ |
| kit_ventilation_blocks_wall_star_desig_62cf | Ventilation Blocks Wall (Star Design) | Jetxon H | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/62cfe0c6-1386-4794-8deb-4cf8e7f1e5c8/ |
| kit_ventilation_grate_47b5 | Ventilation Grate | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/47b5d90f-0bda-49bb-bd74-5089ee37ca8a/ |
| kit_ventilation_pipe_connector_v09_557d | Ventilation pipe connector V09 | Mesk911 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/557d318e-032c-4e8c-83c7-5d7d98f51efc/ |
| kit_ventilation_pipe_long_0bff | Ventilation pipe (long) | Mesk911 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/0bffaa50-6175-4a4b-8393-120460e1cead/ |
| kit_ventilation_unit_1b76 | Ventilation Unit | Occams Render | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/1b762e1b-3aeb-4907-8717-e423ef91178e/ |
| kit_vertical_blinds_a_4b7e | Vertical Blinds A | Sepehr Abbasi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/4b7ed925-2973-493d-87fe-828c4308d001/ |
| kit_vertical_blinds_b_3dee | Vertical Blinds B | Sepehr Abbasi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3dee95a1-acb1-4a40-8095-68143716029c/ |
| kit_wall_fence_182c | Wall fence | REAL SCANS | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/182c3270-16ba-44ff-8195-ef14a537c6c0/ |
| kit_wall_gas_lamp_754d | Wall Gas Lamp | The Doctor By Design | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/754da80e-7d8d-42d1-beb9-3ff1a0fed529/ |
| kit_wall_lamp_1776 | Wall lamp | 3D 1008 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/177694e1-55ef-49d7-a273-9d1b5983f188/ |
| kit_wall_lamp_light_087e | Wall lamp (light) | yossif kh | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/087ef6c3-add7-4013-9a31-8efc96b679fe/ |
| kit_wall_lantern_2366 | Wall lantern | Mikhail Zabolotny | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/2366a5ad-43d8-4181-9206-d00b500aea1d/ |
| kit_wall_lantern_e424 | Wall lantern | Mikhail Zabolotny | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e4248fd2-75f5-416a-9554-b956062dadd8/ |
| kit_wall_pipes_9483 | Wall Pipes | CG ASTONISHED | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/9483b33e-f953-4338-aa24-a9e57d82ed64/ |
| kit_warehouse_main_door_e6b1 | Warehouse Main Door | Davide Tirindelli | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/e6b1f940-e09f-4b82-89cb-759aa1f6734c/ |
| kit_water_tank_0712 | Water Tank | Jon 13 | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/07121957-225a-4685-8ead-212187ad83ac/ |
| kit_water_tank_c470 | Water Tank | calisto3d Costa | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c470bd94-5627-4299-8f40-2a5f314b0555/ |
| kit_watertank_eea2 | WaterTank | Harrison Costa | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/eea2ac4e-189c-4ec2-96ab-06da6453df75/ |
| kit_weathered_dome_security_camera_bd40 | Weathered Dome Security Camera | ARYON | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bd406600-acc2-41a3-abf8-7b11dd49f195/ |
| kit_white_sliding_double_door_f83c | White sliding double door | Flareworks Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/f83c3685-103f-435a-8aa4-918eaf0ad0c8/ |
| kit_window_al_basic_single_rectangle_d6bb | Window AL Basic Single Rectangle | Parametr Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/d6bb554b-4fbc-4b44-8c9b-7bfa83e3c019/ |
| kit_window_al_basic_single_rectangle_o_bdf2 | Window AL Basic Single Rectangle Open | Parametr Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/bdf223ca-3319-4183-b697-e03c9ebf86b3/ |
| kit_window_al_double_short_2951 | Window AL Double Short | Parametr Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/29518419-da21-4dd4-a85e-45882aedbfbf/ |
| kit_window_al_double_tall_3fe1 | Window AL Double Tall | Parametr Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/3fe1ee62-d72f-4ccc-9c0c-8c3715c72c82/ |
| kit_window_al_double_tall_closed_c1ad | Window AL Double Tall Closed | Parametr Studio | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/c1ad4c8b-ca2d-4300-9c1e-b628b499c504/ |
| kit_window_with_iron_balcony_8bfe | Window with Iron Balcony | Adeel afzal | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/8bfe6ca4-3320-4a96-ac90-ee5a8d8f31bd/ |
| kit_window_with_sliding_door_80f0 | Window with sliding door | Robert Restu Pambudi | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/80f0bac0-1b13-4175-965c-ec5c97118ab1/ |
| kit_windows_ac_unit_2e87 | Windows AC Unit | Free poly | BlenderKit cc_zero | https://www.blenderkit.com/asset-gallery-detail/2e878295-734a-49fc-b5db-eedd8d6be6f6/ |
| kit_wooden_door_68fd | Wooden Door | Nick Kotik | BlenderKit royalty_free | https://www.blenderkit.com/asset-gallery-detail/68fdd19e-2bc8-4a21-b169-4af2550996cd/ |

</details>

<details>
<summary><strong>List 2: the free models of 23 December (600 entries)</strong></summary>

### Free models: 601 pieces

Downloaded on 23 December 2026. None of them is marked "NoAI". The walls in "Walls made in Blender" are our own (scripts/make_walls.py).
The BlenderKit library is called Blendkit now. Its Royalty Free models may be used in a game, but not passed on as single files.

#### Boxes, barrels and tools (42)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Barrel 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/Barrel_01 | Barrel_01 |
| Barrel 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/Barrel_02 | Barrel_02 |
| barrel 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/barrel_03 | barrel_03 |
| bench vice 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/bench_vice_01 | bench_vice_01 |
| can rusted | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/can_rusted | can_rusted |
| cardboard box 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/cardboard_box_01 | cardboard_box_01 |
| crowbar 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/crowbar_01 | crowbar_01 |
| drill press 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/drill_press_01 | drill_press_01 |
| dustpan | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dustpan | dustpan |
| garden hose wall mounted 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/garden_hose_wall_mounted_01 | garden_hose_wall_mounted_01 |
| hand truck | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/hand_truck | hand_truck |
| industrial pastic container | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/industrial_pastic_container | industrial_pastic_container |
| industrial storage cart | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/industrial_storage_cart | industrial_storage_cart |
| metal jerrycan | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_jerrycan | metal_jerrycan |
| metal jerrycan green | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_jerrycan_green | metal_jerrycan_green |
| metal tool chest | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_tool_chest | metal_tool_chest |
| metal toolbox | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_toolbox | metal_toolbox |
| oil tin | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/oil_tin | oil_tin |
| picke dirty 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/picke_dirty_01 | picke_dirty_01 |
| plastic broom | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_broom | plastic_broom |
| plastic container | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_container | plastic_container |
| plastic crate 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_crate_01 | plastic_crate_01 |
| plastic crate 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_crate_02 | plastic_crate_02 |
| plastic crate 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_crate_03 | plastic_crate_03 |
| plastic jerrycan | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_jerrycan | plastic_jerrycan |
| portable generator | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/portable_generator | portable_generator |
| portable welding cart | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/portable_welding_cart | portable_welding_cart |
| rubber boots | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rubber_boots | rubber_boots |
| rusted spade 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rusted_spade_01 | rusted_spade_01 |
| sledgehammer 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/sledgehammer_01 | sledgehammer_01 |
| small oil can 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/small_oil_can_01 | small_oil_can_01 |
| spray paint bottles | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/spray_paint_bottles | spray_paint_bottles |
| spray paint bottles 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/spray_paint_bottles_02 | spray_paint_bottles_02 |
| tire pump | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tire_pump | tire_pump |
| tool cart | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tool_cart | tool_cart |
| trowel 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/trowel_01 | trowel_01 |
| watering can metal 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/watering_can_metal_01 | watering_can_metal_01 |
| wooden broom | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_broom | wooden_broom |
| wooden bucket 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_bucket_01 | wooden_bucket_01 |
| wooden bucket 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_bucket_02 | wooden_bucket_02 |
| wooden crate 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_crate_01 | wooden_crate_01 |
| wooden crate 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_crate_02 | wooden_crate_02 |

#### Building parts (74)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| 1.8kw Solar Panels Array | Davide Tirindelli | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/7cee98a3-b476-4ee7-a6ee-61569dd4def7/ | 1_8kw_Solar_Panels_Array_6a8c |
| 3.6kw Roof Solar Panels Array | Davide Tirindelli | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/16e5a4f9-af8b-4f3c-986a-f106be7594f8/ | 3_6kw_Roof_Solar_Panels_Array_a350 |
| Awning | Fridqeir Haynura | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b6b16029-d3cf-4109-9f91-bcc8ba7de449/ | Awning_e508 |
| Barb Wire Metal Fence | Texture Maker | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/014d2594-94b2-4f92-bace-13fb972ce335/ | Barb_Wire_Metal_Fence_f15f |
| Blue Metal Door | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/ae171464-d154-4f6a-bafd-8d6c16a7bf6f/ | Blue_Metal_Door_7203 |
| Cast Iron Fence | The Doctor By Design | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/45f70b96-c031-4860-8109-500ed9a48870/ | Cast_Iron_Fence_4aba |
| Cast Iron Fencing, New, Fleur | The Doctor By Design | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/09e34d04-d62c-48a2-8706-4c6d24917e2f/ | Cast_Iron_Fencing_New_Fleur_3781 |
| Ceramic Roof | Russo 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/79f3ec57-8129-4238-bf68-f9143816a9dd/ | Ceramic_Roof_ef21 |
| Debris of bricks and a wall | Matvey Sheyanov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/00f32996-85d2-4496-a2b0-dac1cb13782b/ | Debris_of_bricks_and_a_wall_e884 |
| Door Metal Old Stone | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/65da6081-ecff-4aae-ae1e-eb74ab1e1fd8/ | Door_Metal_Old_Stone_eb6d |
| exterior aircon unit | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/exterior_aircon_unit | exterior_aircon_unit |
| Fence | Dovydas Alytas | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/890bfe73-ade9-4754-84b0-a2cfec8ad2e2/ | Fence_6d26 |
| Fence Gates | LOW GO | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f789520e-b677-4883-9aab-f0a9c88c448b/ | Fence_Gates_cc60 |
| gate latch 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/gate_latch_01 | gate_latch_01 |
| IBC container | Dovydas Alytas | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/24f0d5a0-a4a3-4d1c-8bcf-5ab585b044b7/ | IBC_container_1f24 |
| Iron grid | Yuki Madness | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/69eadffd-7ef4-4508-a595-563d8404e34e/ | Iron_grid_a719 |
| ladder sectioned 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ladder_sectioned_01 | ladder_sectioned_01 |
| large iron gate | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/large_iron_gate | large_iron_gate |
| Metal door | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/33753a11-f7b4-404a-98b9-0e41f216ada5/ | Metal_door_d9c9 |
| Metal door | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/94438f92-2cd8-4dc8-ae29-7cb683a38589/ | Metal_door_852f |
| Metal door | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/1b046bfb-ad6b-4bfa-bae0-023ed5bf1be7/ | Metal_door_8d18 |
| Metal drain (15cm x 15cm) | Flareworks Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b5fe3ccf-07b3-4dfa-9c15-a3d08ae3ff91/ | Metal_drain_15cm_x_15cm_0728 |
| modular airduct circular 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_airduct_circular_01 | modular_airduct_circular_01 |
| modular airduct rectangular 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_airduct_rectangular_01 | modular_airduct_rectangular_01 |
| modular chainlink fence | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_chainlink_fence | modular_chainlink_fence |
| modular factory facade | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_factory_facade | modular_factory_facade |
| modular fire escape | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_fire_escape | modular_fire_escape |
| modular industrial pipes 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_industrial_pipes_01 | modular_industrial_pipes_01 |
| modular metal gutter | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_metal_gutter | modular_metal_gutter |
| modular pipes | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_pipes | modular_pipes |
| modular pipes plastic 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_pipes_plastic_01 | modular_pipes_plastic_01 |
| modular urban apartments facade | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_urban_apartments_facade | modular_urban_apartments_facade |
| Old Air Conditioner | Anton Damyanov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/851a49e9-d873-4697-9f87-f8ededc2d6f1/ | Old_Air_Conditioner_55f8 |
| Old Brick Wall | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b995a90a-9a56-4913-8b16-cef3ef25561a/ | Old_Brick_Wall_ffea |
| Old Window | Giorgi Samukashvili | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6f20444f-d51b-47da-a895-d8ea5aae6872/ | Old_Window_8669 |
| Old Window 02 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/24b8c3ac-fedb-4eee-b025-eb28a01dfdc9/ | Old_Window_02_78ba |
| Old Wood White Door Metal | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/c759e33d-8da5-42bd-a099-a12c53159eb9/ | Old_Wood_White_Door_Metal_e64a |
| Outdoor Split Air Conditioner | Vavrinec Foltan | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/435842dd-ab32-4f86-978a-e5a9e019f537/ | Outdoor_Split_Air_Conditioner_e933 |
| Overgrown Brick Wall | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/218453e7-d138-4dd8-9aac-5ede35fe16e4/ | Overgrown_Brick_Wall_4f53 |
| Plaster ancient trim ornament | Thomas Jeanne | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f8f8a762-87a6-4b2f-a4e4-df47bc831eda/ | Plaster_ancient_trim_ornament_6dcc |
| rollershutter door | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rollershutter_door | rollershutter_door |
| rollershutter window 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rollershutter_window_01 | rollershutter_window_01 |
| rollershutter window 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rollershutter_window_02 | rollershutter_window_02 |
| rollershutter window 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rollershutter_window_03 | rollershutter_window_03 |
| Rooftop Tile | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ea56c881-f633-4d35-88c8-08b48d222be6/ | Rooftop_Tile_115a |
| Rooftop Tiles | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c78ee4c4-9711-4aa4-bec5-ef842f460106/ | Rooftop_Tiles_3805 |
| Scan Brick Moss Road | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/8d43f58f-47e4-4c02-8a24-d98f7229b5ea/ | Scan_Brick_Moss_Road_5034 |
| Scan Brick Moss Wall | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/eaea2822-1895-45a3-aec7-62012b519743/ | Scan_Brick_Moss_Wall_6f72 |
| Scan Door Brick Wall Building | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/a9e5c660-17b0-46d9-8310-914159a10c3d/ | Scan_Door_Brick_Wall_Building_2ec7 |
| Scan Door Brick Wall Building 5 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/963691e1-de91-4cdf-8b8f-3bed6e73bef8/ | Scan_Door_Brick_Wall_Building_5_c23f |
| Scan Door Brick Wall Building 7 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/9c262862-0980-4be3-a857-db1a48ab2d77/ | Scan_Door_Brick_Wall_Building_7_5571 |
| Scan Old Building Street | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/9bb67ecc-a31f-4390-a576-018e57d634e8/ | Scan_Old_Building_Street_d8c0 |
| Scan Old Windows 03 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/55eeac5d-537a-4db6-9668-61a9c4e10112/ | Scan_Old_Windows_03_bce0 |
| Scan Old Windows 04 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/553de44c-4634-4647-a430-8aa42edcf121/ | Scan_Old_Windows_04_9bbc |
| Scan Street wall | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/ad9db580-adbc-4549-8586-1ff70b77368a/ | Scan_Street_wall_b2d1 |
| Shutter | pankaj kumar | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/29a73304-3d83-46a8-90ca-774548537a2b/ | Shutter_ebf2 |
| Simple wooden room/bathroom door | Calebe Moreira | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/042f7aab-fbaa-4b2e-8a43-53d1a95f7cd5/ | Simple_wooden_room_bathroom_door_7a32 |
| Sliding multi pane window | Flareworks Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c93a2917-1c54-44c9-b8fe-a5d17adc92b4/ | Sliding_multi_pane_window_528a |
| Steel gate for outdoor areas | Flareworks Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b9d5bfce-b5c0-4970-bdaa-d3585e06f5b1/ | Steel_gate_for_outdoor_areas_5640 |
| Stone and brick Old scanned Wall | Jordi Se-Cam | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6a2fc329-96fa-4679-8232-dc43cbe12dff/ | Stone_and_brick_Old_scanned_Wall_4fd3 |
| Stone Wall | Alexander Handjiev | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/15e62ff6-ad6e-4b73-a726-2c7e01032b8e/ | Stone_Wall_c173 |
| Street Stairs | PBRPX | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/19cb6356-21a9-44bb-a153-5d57be83e2e8/ | Street_Stairs_b3f5 |
| Ventilation Blocks Wall (Round Design) | Jetxon H | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/024bbd04-ff97-4cd9-b1d5-8988c15de3bf/ | Ventilation_Blocks_Wall_Round_Design_7c3d |
| Ventilation Blocks Wall (Star Design) | Jetxon H | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/deefb6b9-8a00-4aa0-b19c-2042ae0fe4ab/ | Ventilation_Blocks_Wall_Star_Design_62cf |
| WaterTank | Harrison Costa | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/fbd59f8b-fd4e-4440-86f9-09aad0e9f906/ | WaterTank_eea2 |
| Window | Jan Holinka | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/faa744ad-072e-48b9-84da-bae456c2aef7/ | Window_3133 |
| Window AL Double Tall | Parametr Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/46d69a4c-b622-4371-8f05-33ef0838bc4b/ | Window_AL_Double_Tall_3fe1 |
| Wood Old Door Metal Retro | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/484ad377-cda4-43ee-9e5d-87f825b373d7/ | Wood_Old_Door_Metal_Retro_1d0d |
| Wooden Door | Calebe Moreira | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3bb0973c-1361-4848-a9c9-3e28902bc26a/ | Wooden_Door_e250 |
| Wooden Door | Nick Kotik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/36281494-584f-4405-b0c6-2a669a77f270/ | Wooden_Door_68fd |
| Wooden Door | Nick Kotik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/403b10b9-92a4-4b3a-a3c5-e0261eb768a0/ | Wooden_Door_3978 |
| wooden ladder | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_ladder | wooden_ladder |
| wooden ladder 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_ladder_02 | wooden_ladder_02 |
| Wooden Window | N9 Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3088d7aa-164b-4f32-a479-9d1dbac5400f/ | Wooden_Window_659d |

#### Chairs, tables and lamps (41)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| caged hanging light | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/caged_hanging_light | caged_hanging_light |
| ceiling fan | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ceiling_fan | ceiling_fan |
| dining chair 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dining_chair_02 | dining_chair_02 |
| folding wooden stool | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/folding_wooden_stool | folding_wooden_stool |
| hanging industrial lamp | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/hanging_industrial_lamp | hanging_industrial_lamp |
| industrial caged sconce | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/industrial_caged_sconce | industrial_caged_sconce |
| industrial wall lamp | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/industrial_wall_lamp | industrial_wall_lamp |
| industrial wall sconce | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/industrial_wall_sconce | industrial_wall_sconce |
| lightbulb 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/lightbulb_01 | lightbulb_01 |
| lightbulb led | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/lightbulb_led | lightbulb_led |
| metal office desk | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_office_desk | metal_office_desk |
| metal stool 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_stool_01 | metal_stool_01 |
| metal stool 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_stool_02 | metal_stool_02 |
| metal stool 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_stool_03 | metal_stool_03 |
| modern ceiling lamp 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modern_ceiling_lamp_01 | modern_ceiling_lamp_01 |
| mounted fluorescent lights | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/mounted_fluorescent_lights | mounted_fluorescent_lights |
| outdoor table chair set 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/outdoor_table_chair_set_01 | outdoor_table_chair_set_01 |
| painted wooden bench | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_bench | painted_wooden_bench |
| painted wooden cabinet | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_cabinet | painted_wooden_cabinet |
| painted wooden cabinet 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_cabinet_02 | painted_wooden_cabinet_02 |
| painted wooden chair 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_chair_01 | painted_wooden_chair_01 |
| painted wooden chair 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_chair_02 | painted_wooden_chair_02 |
| painted wooden stool | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_stool | painted_wooden_stool |
| painted wooden table | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_table | painted_wooden_table |
| plastic monobloc chair 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_monobloc_chair_01 | plastic_monobloc_chair_01 |
| SchoolChair 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/SchoolChair_01 | SchoolChair_01 |
| SchoolDesk 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/SchoolDesk_01 | SchoolDesk_01 |
| small wooden table 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/small_wooden_table_01 | small_wooden_table_01 |
| Television 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/Television_01 | Television_01 |
| television 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/television_02 | television_02 |
| vintage oil lamp | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/vintage_oil_lamp | vintage_oil_lamp |
| wall clock | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wall_clock | wall_clock |
| wooden bookshelf worn | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_bookshelf_worn | wooden_bookshelf_worn |
| wooden picnic table | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_picnic_table | wooden_picnic_table |
| wooden stool 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_stool_01 | wooden_stool_01 |
| wooden stool 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_stool_02 | wooden_stool_02 |
| wooden table 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_table_02 | wooden_table_02 |
| WoodenChair 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/WoodenChair_01 | WoodenChair_01 |
| WoodenTable 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/WoodenTable_01 | WoodenTable_01 |
| WoodenTable 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/WoodenTable_02 | WoodenTable_02 |
| WoodenTable 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/WoodenTable_03 | WoodenTable_03 |

#### Harbour (6)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Anchor | Felipe de Melo | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b271ad96-2b46-4b0d-94fd-c91c39e57ad3/ | Anchor_b1ff |
| Lateral Sea Marker | Poly Haven | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/8faafa57-fc00-4d6f-8953-61ea639219b0/ | Lateral_Sea_Marker_1c35 |
| Rope with Easy Physics | Nicolai Prodromov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/82d57e4f-cb79-4dc8-96a4-c57963ac95b1/ | Rope_with_Easy_Physics_ba7d |
| Shipping container | Cenek Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6fe6c9d8-36b1-4349-ad7d-a75190442f1e/ | Shipping_container_c1a0 |
| Shipping crane | Cenek Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8875effd-e19b-4fe8-933c-72dad8600d20/ | Shipping_crane_ce3e |
| UsedShippingContainer | Nikhil Mathavan | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f3b467e4-5369-4775-97f4-e4bcb64aeebb/ | UsedShippingContainer_a2b3 |

#### India (18)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Ancient Mossy Stone Column | Brave Heart | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/440c5f37-9b35-489d-8d96-e9e475b636d5/ | Ancient_Mossy_Stone_Column_ea16 |
| Antique Brass Incense Burner | Jerry Aldrich | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3c608ff6-0d4d-4a7c-8569-490a4613b30d/ | Antique_Brass_Incense_Burner_ed82 |
| Black Stone Ganesha Statue | Dennis Hafemann | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/bd564515-8665-44fe-82db-b9a9b2a20a02/ | Black_Stone_Ganesha_Statue_2d5b |
| Bronze Bell | Squid Paster | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/fe3131f4-e44d-4cc3-8ae4-1fefda4058a3/ | Bronze_Bell_f420 |
| Carved Temple Column | Brave Heart | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d8fb292f-f48d-4653-866f-44593bd452a0/ | Carved_Temple_Column_e4ba |
| Cow dung | PBRPX | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/b66b5d7b-3b80-4507-be74-dcaac1838c7c/ | Cow_dung_6020 |
| Cricked Ball Photoscan (Loved) | Take Refuge TV | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/abdd4216-12f1-43c6-bc8c-89844637c3d2/ | Cricked_Ball_Photoscan_Loved_4b89 |
| Diya | SUMIRAM | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/949f2e1c-c7e2-4d91-a055-12a69df3ca8a/ | Diya_5880 |
| Domestic cat (rigged) | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/731d9ed6-cbe6-4ab5-b9cc-105f021457ba/ | Domestic_cat_rigged_6b3b |
| Incense Burner | Seatla Morake | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/66b5823b-cf71-4703-8a00-1feeb4311404/ | Incense_Burner_a3d9 |
| Indian bamboo basket | GoldFish CG | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c8eb02dc-5d20-4cfc-8c9e-4a46b15b8e3c/ | Indian_bamboo_basket_578a |
| Indian Weave Basket | Rick Van Dyk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3cffc520-3b00-4620-8277-a8468de2bbe3/ | Indian_Weave_Basket_b9de |
| Lord Shiva Meditating Weathered Stone | Eleanie | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/45c7f51a-b9a9-4162-b9ce-d6c1951c63fd/ | Lord_Shiva_Meditating_Weathered_Stone_df20 |
| Pillar of Fruitfulness | Famous Statues by dadadesign | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d69f5785-5fb8-4446-8a6f-94bb8211d046/ | Pillar_of_Fruitfulness_4334 |
| Shiv Lingam | Rahul Goyal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b91117c6-5308-48a4-b99e-e7d5dfb20ddf/ | Shiv_Lingam_7484 |
| Smoking Incense | Nicolas Prigent | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/55a34eeb-be61-4588-9e58-5e4b71bfe034/ | Smoking_Incense_bf76 |
| Standing Ganesha Statue Carved  Stone | Eleanie | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/27f28beb-cc9f-4bec-b2f9-a4be1c2ba483/ | Standing_Ganesha_Statue_Carved_Stone_b31e |
| Trident - Shiv Trishul | Rahul Goyal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e7c56938-a2c0-4cce-8467-e8e10366cd58/ | Trident_Shiv_Trishul_ac7f |

#### Plants and grass (87)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| A pot of basil | Alexander Novgorodtsev | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e4d0dd5a-481b-4ee9-b5ee-5d5db787696d/ | A_pot_of_basil_9bf0 |
| anthurium botany 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/anthurium_botany_01 | anthurium_botany_01 |
| bark debris 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/bark_debris_01 | bark_debris_01 |
| Broken Flower Pot | Japhet Mark | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e9db0e71-2b7b-4c22-a71f-a5990fc41b4e/ | Broken_Flower_Pot_10e6 |
| calathea orbifolia 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/calathea_orbifolia_01 | calathea_orbifolia_01 |
| celandine 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/celandine_01 | celandine_01 |
| Climbing Vine - Leaf 05 | HUY TRAN | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/54ddf779-ce06-4d62-b288-ae277e0f403c/ | Climbing_Vine_Leaf_05_0d8d |
| Climbing Vine - Leaf 09 | HUY TRAN | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/14fb3f20-62c1-4b38-ad5a-5f042cc2e367/ | Climbing_Vine_Leaf_09_b099 |
| Climbing Vine - Leaf 12 | HUY TRAN | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/525ff0bf-9b99-4054-937f-9f3803afc217/ | Climbing_Vine_Leaf_12_a060 |
| Climbing Vine - Leaf 15 | HUY TRAN | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/dc5bac5e-3d72-4522-8914-d518043b5f75/ | Climbing_Vine_Leaf_15_458e |
| dandelion 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dandelion_01 | dandelion_01 |
| Discarded Flower Pot | PBRPX | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/73fed767-438f-4ca9-bee8-b001d0582347/ | Discarded_Flower_Pot_b1e7 |
| dry branches medium 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dry_branches_medium_01 | dry_branches_medium_01 |
| Empty Flower pot | Japhet Mark | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/0cfa1cc9-693a-4c81-837b-91f4e544de94/ | Empty_Flower_pot_7768 |
| Facade Vine | Felipe de Melo | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/4db4d2f4-99e5-452e-bebd-6a8980995175/ | Facade_Vine_bc15 |
| fern 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/fern_02 | fern_02 |
| Flower | Soran Mohammadi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b9bf2c26-92ad-4e9d-a5b6-6c81722295f8/ | Flower_d5b7 |
| Flower Bird Of ParadiseBird | Pandora Land | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/70feefdf-6db9-4fbf-965d-32c07e92d0f8/ | Flower_Bird_Of_ParadiseBird_0077 |
| flower empodium | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/flower_empodium | flower_empodium |
| flower gazania | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/flower_gazania | flower_gazania |
| flower heliophila | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/flower_heliophila | flower_heliophila |
| Flower Pot | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/65fdb623-5eff-488f-a8fb-28fc8e7f2e4b/ | Flower_Pot_be1a |
| Flower pots collection | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/172926fb-7e13-43c0-9113-6992746d9868/ | Flower_pots_collection_1392 |
| Flower Sunflower Medium | Amanpreet Bajwa | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/2bd6db3a-83eb-4573-9dbd-687736c52b8f/ | Flower_Sunflower_Medium_d446 |
| Flower tendrill | Carpenter_74 | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1a1a179e-a3e2-4ec7-9122-5abd6d295d78/ | Flower_tendrill_051f |
| flower ursinia | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/flower_ursinia | flower_ursinia |
| Flower vase | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/24723dfe-6ed6-41d6-a3d0-5d2ceea600bd/ | Flower_vase_fe6e |
| Garden Flower Pot | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8cb2edb8-2427-4ed4-8cab-cc32e6966329/ | Garden_Flower_Pot_5ab3 |
| Grass | Ibrohim Toxirov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/88d93cb6-59b9-4dab-8fe1-0933e71dd8d8/ | Grass_0b73 |
| Grass | Arsha Flora | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c9b46fa8-b9ce-4dcb-af2a-4311dd3d91fb/ | Grass_7044 |
| grass bermuda 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/grass_bermuda_01 | grass_bermuda_01 |
| Grass cluster | Haseeb Ahmed | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/65b2b912-06e6-4966-8496-ffc6fb7558c7/ | Grass_cluster_edf5 |
| grass medium 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/grass_medium_01 | grass_medium_01 |
| grass medium 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/grass_medium_02 | grass_medium_02 |
| Hanging Plant | Daniela Padrón | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a382cb68-a57f-4d87-a766-99e7c82bef4f/ | Hanging_Plant_a856 |
| Hedge Grass Wall | Ibrohim Toxirov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/fcea7894-0765-406c-a0ba-1d7317f849c7/ | Hedge_Grass_Wall_9a5d |
| High grass clump | Slinc_HD Janzen | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/b21584e9-56bb-43a2-b00b-f0bd7e1e6c03/ | High_grass_clump_973a |
| IB-Hedge Grass Block | Ibrohim Toxirov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8f6665b5-65ff-4570-8e4f-0664cb2fefa2/ | IB_Hedge_Grass_Block_4647 |
| IB-Hedge Grass Slab | Ibrohim Toxirov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9b7f7945-e6d9-45a4-a7ad-73344a0b100e/ | IB_Hedge_Grass_Slab_257a |
| Indoor Aloe Vera Plant | Misk Pixel | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6c323ad3-2032-4261-bbf6-a97e10adc254/ | Indoor_Aloe_Vera_Plant_f726 |
| Indoor plant | Rohma Ansari | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ca340edd-e4c8-4560-8ee2-203087a8dd04/ | Indoor_plant_5133 |
| Indoor Plant Kit.022 | Arsha Flora | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f5de2037-7c2b-41a9-88a8-0653e6589849/ | Indoor_Plant_Kit_022_0ebc |
| Ivy particle preset | Blendkit Community | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/050c8089-cca6-4753-87be-509ce4f88a40/ | Ivy_particle_preset_f613 |
| Large Flower Pot with plant | Rick Van Dyk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b2423033-90d4-4ed9-9e00-81aff1793632/ | Large_Flower_Pot_with_plant_690d |
| Marguerite flowers | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/0216e98a-1f4d-4a04-8e58-d59d1bb5ff42/ | Marguerite_flowers_9c41 |
| Modular ficus plant | Matteo Pascale | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c35f0046-1e61-43c2-b4d4-04b00a05c244/ | Modular_ficus_plant_a5b8 |
| moss 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/moss_01 | moss_01 |
| nettle plant | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/nettle_plant | nettle_plant |
| pachira aquatica 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/pachira_aquatica_01 | pachira_aquatica_01 |
| Pampass Flower pot | AmJViZ | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c90d1d1f-9421-430c-adec-c84e9868ceff/ | Pampass_Flower_pot_7820 |
| periwinkle plant | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/periwinkle_plant | periwinkle_plant |
| Phlox subulata | Alexander Novgorodtsev | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/767563df-954a-4b4d-85ff-57b98ccd5774/ | Phlox_subulata_fd4c |
| Pile of Autumn Leaves Photoscan | Kirill Alexandrov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/588d64ca-322a-44b4-819e-f31cab2b018d/ | Pile_of_Autumn_Leaves_Photoscan_1ef9 |
| Plant pot | antoine f | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b111caa5-3f36-4443-84df-865e516913bc/ | Plant_pot_3190 |
| Plant Pot Small | Mike Radjabov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f52012e9-c39a-47cc-bcd4-9fa3b2220c04/ | Plant_Pot_Small_3be6 |
| planter box 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/planter_box_01 | planter_box_01 |
| planter box 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/planter_box_02 | planter_box_02 |
| planter box 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/planter_box_03 | planter_box_03 |
| planter pot clay | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/planter_pot_clay | planter_pot_clay |
| Plants Bird Of ParadiseBird Vase | Pandora Land | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b2089c42-d9b2-4a0d-bb8f-aa01f0c16ff8/ | Plants_Bird_Of_ParadiseBird_Vase_ca0d |
| potted plant 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/potted_plant_01 | potted_plant_01 |
| potted plant 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/potted_plant_02 | potted_plant_02 |
| potted plant 04 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/potted_plant_04 | potted_plant_04 |
| Potted Strelitzia | Ken Xie | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/2ff0d25c-0225-42af-8cb1-db606ff70fef/ | Potted_Strelitzia_a307 |
| Pottery Big Belly Bucket Rounded Pyramid | Dennis Hafemann | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e56e54e2-10e4-484c-b0c2-81cc4fb849c8/ | Pottery_Big_Belly_Bucket_Rounded_Pyramid_2588 |
| Realistic grass clump | 3dhub | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/863a24b6-6b4a-4987-aaae-b14607374d5b/ | Realistic_grass_clump_6fb0 |
| Red rose flower | Soran Mohammadi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d787bf32-f23c-40d5-be61-03fda5207109/ | Red_rose_flower_f357 |
| root cluster 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/root_cluster_01 | root_cluster_01 |
| root cluster 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/root_cluster_02 | root_cluster_02 |
| shrub 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/shrub_01 | shrub_01 |
| shrub 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/shrub_02 | shrub_02 |
| shrub 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/shrub_03 | shrub_03 |
| shrub 04 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/shrub_04 | shrub_04 |
| shrub sorrel 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/shrub_sorrel_01 | shrub_sorrel_01 |
| single root | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/single_root | single_root |
| Small bush plant | Soran Mohammadi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/58afcec9-d595-4530-b732-6cfe6460a7e2/ | Small_bush_plant_0967 |
| Small Grass | Slinc_HD Janzen | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/cf857989-7330-43bb-8926-e912e04c415a/ | Small_Grass_6f09 |
| Small Grass Patch | EB Adventure Photoscans | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/64a66ff2-1eff-4960-b727-dc8b0de3e3b1/ | Small_Grass_Patch_61df |
| Tropical plants set 01.5 | sahra javid | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/da9eea55-dc74-483c-99b7-751decd357b1/ | Tropical_plants_set_01_5_a8da |
| Uncut summer grass for scettering | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f0104702-2242-4b54-a9a5-318aa1d29fa5/ | Uncut_summer_grass_for_scettering_9b40 |
| Weed plant | Poly Haven | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/58451261-fd8b-4dfd-9414-6b62b8bd0f95/ | Weed_plant_5aa6 |
| weed plant 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/weed_plant_02 | weed_plant_02 |
| Weed plant for scattering | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b2aa5084-385e-4d9c-bb41-8c38071447dd/ | Weed_plant_for_scattering_22e6 |
| Wild Grass Patch 2 | EB Adventure Photoscans | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c004b734-a390-434f-add5-55fcbd5f0858/ | Wild_Grass_Patch_2_e360 |
| Wild Grass Patch 3 | EB Adventure Photoscans | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f81d0383-94e7-47bb-b8d1-9bb7cf31c937/ | Wild_Grass_Patch_3_be15 |
| wild rooibos bush | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wild_rooibos_bush | wild_rooibos_bush |
| Wild White Flower Patch | EB Adventure Photoscans | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/260e02ff-53ea-433f-953f-a172679fb781/ | Wild_White_Flower_Patch_9df7 |

#### Rocks (25)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| boulder 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/boulder_01 | boulder_01 |
| Boulders (Photoscanned) | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/252a66ef-baaf-4f38-b667-33562ca6a658/ | Boulders_Photoscanned_d8b4 |
| coast land rocks 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_land_rocks_02 | coast_land_rocks_02 |
| coast land rocks 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_land_rocks_03 | coast_land_rocks_03 |
| coast land rocks 04 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_land_rocks_04 | coast_land_rocks_04 |
| coast rocks 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_rocks_01 | coast_rocks_01 |
| coast rocks 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_rocks_02 | coast_rocks_02 |
| coast rocks 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_rocks_03 | coast_rocks_03 |
| coast rocks 05 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/coast_rocks_05 | coast_rocks_05 |
| Moss Rock Group | Calvin Serrano | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d270fa47-306c-45a7-b0c8-0bf3243f8609/ | Moss_Rock_Group_6c1f |
| Moss Rock Wall | Calvin Serrano | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/4510dc76-307f-4424-915b-0ff3b313d76a/ | Moss_Rock_Wall_e0c9 |
| Mossy Rock Pile 01 | Matthew Ames | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/dda15ab4-c367-4f46-a690-82db5db75811/ | Mossy_Rock_Pile_01_a5bb |
| Mountain Rock | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/31bab311-eff9-4362-ad84-948d3336fbb8/ | Mountain_Rock_047c |
| namaqualand rocks 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/namaqualand_rocks_01 | namaqualand_rocks_01 |
| namaqualand stones 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/namaqualand_stones_01 | namaqualand_stones_01 |
| Red Flat Stone With Moss | Dennis Hafemann | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/81c7a144-a4b6-4f0e-af62-d081b1bf4254/ | Red_Flat_Stone_With_Moss_e328 |
| rock 07 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_07 | rock_07 |
| rock 09 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_09 | rock_09 |
| rock face 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_face_01 | rock_face_01 |
| rock face 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_face_02 | rock_face_02 |
| rock moss set 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_moss_set_01 | rock_moss_set_01 |
| rock moss set 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rock_moss_set_02 | rock_moss_set_02 |
| Rock Pile | Matteo Pascale | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/4f0020f4-8079-4b5c-bb4d-27702cce8577/ | Rock_Pile_b315 |
| sand rocks small 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/sand_rocks_small_01 | sand_rocks_small_01 |
| stone 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/stone_01 | stone_01 |

#### Shop and stall things (141)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| 3DBread001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread001 | acg_3DBread001 |
| 3DBread002 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread002 | acg_3DBread002 |
| 3DBread005 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread005 | acg_3DBread005 |
| 3DBread007 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread007 | acg_3DBread007 |
| 3DBread008 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread008 | acg_3DBread008 |
| 3DBread010 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread010 | acg_3DBread010 |
| 3DBread011 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread011 | acg_3DBread011 |
| 3DBread013 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DBread013 | acg_3DBread013 |
| 3DCake001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DCake001 | acg_3DCake001 |
| 3DCookie001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DCookie001 | acg_3DCookie001 |
| 3DCucumber001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DCucumber001 | acg_3DCucumber001 |
| 3DMango001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DMango001 | acg_3DMango001 |
| 3DMelon001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DMelon001 | acg_3DMelon001 |
| 3DPastry001 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DPastry001 | acg_3DPastry001 |
| 3DPastry002 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DPastry002 | acg_3DPastry002 |
| 3DPastry003 | ambientCG | CC0 (free for everything) | https://ambientcg.com/a/3DPastry003 | acg_3DPastry003 |
| 50kg burlap sacks of grain | Dovydas Alytas | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f6f6afad-3dca-48be-b831-d4552a4a7841/ | 50kg_burlap_sacks_of_grain_4636 |
| all purpose cleaner | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/all_purpose_cleaner | all_purpose_cleaner |
| Antique Kitchen Scale | Rick Van Dyk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/86159a2e-f197-43a1-98bc-3e555930a567/ | Antique_Kitchen_Scale_26d8 |
| Backdrop_Cloth_08 | Mobolaji_3D Dele-Adelodun | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c11b688f-be6b-4967-b101-7042a2d432cf/ | Backdrop_Cloth_08_2b8e |
| Bag Scan | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/90bc609f-7ab0-48e4-b34b-a3e49f9e1069/ | Bag_Scan_2a1e |
| Bamboo basket | Blendkit Community | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/244a0e88-047a-4920-93a5-e59cd776c346/ | Bamboo_basket_f792 |
| bananas | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/bananas | bananas |
| Bananas | Poly Haven | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/f0fe4fb3-1ce0-41f0-897b-879b7e9c3f6f/ | Bananas_cc08 |
| BarberShopChair 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/BarberShopChair_01 | BarberShopChair_01 |
| Basket for clothes | Patryk Zemsta | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/0e4461a3-0663-4a24-92cc-b92a92c99c51/ | Basket_for_clothes_6911 |
| Big burlap sack | Dovydas Alytas | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/20a54280-df4d-4234-9365-ffd68ab1788a/ | Big_burlap_sack_a215 |
| bleach bottle | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/bleach_bottle | bleach_bottle |
| Books Pack | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c22b5e29-8736-494f-9cbd-d13733a14903/ | Books_Pack_6a18 |
| Box of pears photoscanned 4k | Kirill Alexandrov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/91ff8699-5cd7-45e5-ab45-be5a10c2a5c4/ | Box_of_pears_photoscanned_4k_5949 |
| Box of strawberries | Kirill Alexandrov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6c8f2294-bed4-4848-8e24-c9dc0a513280/ | Box_of_strawberries_fe59 |
| brass diya lantern | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_diya_lantern | brass_diya_lantern |
| brass pan 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_pan_01 | brass_pan_01 |
| brass pot 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_pot_01 | brass_pot_01 |
| brass pot 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_pot_02 | brass_pot_02 |
| brass vase 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_vase_01 | brass_vase_01 |
| brass vase 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_vase_02 | brass_vase_02 |
| brass vase 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_vase_03 | brass_vase_03 |
| brass vase 04 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/brass_vase_04 | brass_vase_04 |
| Bunch Bananas | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d40fc65b-1e7f-47ad-830e-f86b9b6e4e80/ | Bunch_Bananas_fd9d |
| Cardboard box | Matteo Pascale | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/2ea02667-47d2-4c3e-9207-5a1ac8823140/ | Cardboard_box_6cb0 |
| Cardboardbox | Take Refuge TV | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/4d333794-775c-4f6e-ab49-339db5485552/ | Cardboardbox_7dfc |
| carrot cake | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/carrot_cake | carrot_cake |
| carved wooden elephant | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/carved_wooden_elephant | carved_wooden_elephant |
| CashRegister 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/CashRegister_01 | CashRegister_01 |
| ceramic pot | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ceramic_pot | ceramic_pot |
| ceramic vase 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ceramic_vase_01 | ceramic_vase_01 |
| ceramic vase 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ceramic_vase_02 | ceramic_vase_02 |
| ceramic vase 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ceramic_vase_03 | ceramic_vase_03 |
| Chair white plastic-01 | jhon maycon | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f1564972-4e39-4397-8fbb-dec30d8ce81d/ | Chair_white_plastic_01_907e |
| Chicken Burger | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/eb05f90f-70ba-468f-8b7f-be9c8cdbe3ec/ | Chicken_Burger_fae5 |
| Chicken Patty | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e014a31e-ef3e-4e76-bc5d-37d04bdaf751/ | Chicken_Patty_9823 |
| Chicken Patty | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/cf927a0f-e778-4585-8bc3-89852b0393cc/ | Chicken_Patty_8581 |
| Chicken Roll | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/06f96a22-1930-4e04-a0d9-d202bfc45484/ | Chicken_Roll_3557 |
| Chicken Sandwich | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/dfec3dac-0848-4078-8276-2470e35c83b9/ | Chicken_Sandwich_8965 |
| cleaner tin 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/cleaner_tin_01 | cleaner_tin_01 |
| clipboard | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/clipboard | clipboard |
| Clothes Rack with coat hangers | Take Refuge TV | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/46631fe6-59d6-4d32-ac72-34823c9bfd90/ | Clothes_Rack_with_coat_hangers_ad44 |
| Coconut scan | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8d7e0f68-4558-4144-806d-eaa812acf86d/ | Coconut_scan_d4cc |
| Coda Fridge | Sebastian Villanueva | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/00bd0eea-aa6a-43bc-a969-6dc53acfbc33/ | Coda_Fridge_e2cd |
| CoffeeCart 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/CoffeeCart_01 | CoffeeCart_01 |
| croissant | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/croissant | croissant |
| Desk Fan | Muhammad Ilyas Bangash | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/08a71f61-72f5-48a4-84cc-910058f553be/ | Desk_Fan_6c9f |
| dirty football | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dirty_football | dirty_football |
| drain cleaner | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/drain_cleaner | drain_cleaner |
| Egg 04 | Joshua Whitney | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/226892ce-e33f-44c1-9086-33228361f26a/ | Egg_04_2414 |
| Electric fan | Kin Chen | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/bccee933-7fae-4cbc-8d84-8bc3758600a2/ | Electric_fan_de88 |
| electric stove | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/electric_stove | electric_stove |
| Folded Clothes Stack | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/994f76b2-e72e-4bf2-9a3c-651dff9bcd0b/ | Folded_Clothes_Stack_4fdb |
| food apple 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_apple_01 | food_apple_01 |
| food avocado 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_avocado_01 | food_avocado_01 |
| food ginger 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_ginger_01 | food_ginger_01 |
| food kiwi 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_kiwi_01 | food_kiwi_01 |
| food lime 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_lime_01 | food_lime_01 |
| food lychee 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_lychee_01 | food_lychee_01 |
| food pears asian 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_pears_asian_01 | food_pears_asian_01 |
| food pomegranate 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/food_pomegranate_01 | food_pomegranate_01 |
| football | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/football | football |
| Garlic | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3e46cffb-1c21-49c3-a3b2-4fe2bca0ac2d/ | Garlic_7fd7 |
| Gas Can | Texture Maker | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a874a042-a343-4f8d-8f2e-0b9fd22aacfc/ | Gas_Can_ec3e |
| Gas cylinder | pankaj kumar | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9f78deed-22ad-4cca-ba45-0e22ab0737f6/ | Gas_cylinder_0956 |
| Gorenje fridge freezer | Mesk911 | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/96e33c05-71df-4560-93ce-51be9f7bb71e/ | Gorenje_fridge_freezer_68f2 |
| Grey Fabric Backpack with Leather | NK Productions | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d05bf8d7-ca90-46aa-b5b7-9b44f02f7a73/ | Grey_Fabric_Backpack_with_Leather_fa97 |
| hamburger buns | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/hamburger_buns | hamburger_buns |
| jug 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/jug_01 | jug_01 |
| lemon | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/lemon | lemon |
| long life food | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/long_life_food | long_life_food |
| Mango | Matheus Godoi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a0729c70-6de1-4902-bb21-92d04d4ef8f7/ | Mango_a813 |
| Mango01 | V Vanski | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6a1daf5b-8929-4943-beb8-cc5cd2067e89/ | Mango01_b3b5 |
| Market Apple Boxes | Kirill Alexandrov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e2fc1d98-1784-4150-8d15-f038d4762b6c/ | Market_Apple_Boxes_3104 |
| Meat shop counter + fridge | Professor Franco Difilippo | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/43f0d38c-5222-4c7d-92a1-89aae425d3c2/ | Meat_shop_counter_fridge_cdf8 |
| metal jug | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_jug | metal_jug |
| Metal Storage Shelf | Mobolaji_3D Dele-Adelodun | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/13bfbdb9-2646-4695-a104-4fa4c4ba5e34/ | Metal_Storage_Shelf_7150 |
| Metal/ Wood Storage Shelf | Mobolaji_3D Dele-Adelodun | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/54c585d7-05a7-4171-9168-563a741a47b9/ | Metal_Wood_Storage_Shelf_ea04 |
| Metalic Cart | Jan Hecl | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/abb1fcf3-9f70-474e-a1d7-7424e09d26f2/ | Metalic_Cart_c9ee |
| modified thermos | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modified_thermos | modified_thermos |
| multi cleaner 5 litre | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/multi_cleaner_5_litre | multi_cleaner_5_litre |
| multi cleaner bottle | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/multi_cleaner_bottle | multi_cleaner_bottle |
| office notepads | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/office_notepads | office_notepads |
| Old dark saucepan | Crazy0_0Cat | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/10d7aae5-a84d-44a4-ab26-512520515939/ | Old_dark_saucepan_fbe0 |
| Old Newspaper | calisto3d Costa | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/62e006d2-31b9-4de2-9260-68a9bc4016a5/ | Old_Newspaper_c1da |
| Orange | V Vanski | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/61d5857a-2b19-48fa-9c07-c5cb8385045e/ | Orange_5129 |
| ornate mirror 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ornate_mirror_01 | ornate_mirror_01 |
| painted wooden shelves | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/painted_wooden_shelves | painted_wooden_shelves |
| Papaya (big) | Japhet Mark | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6ba22f37-c49d-47c7-bfbf-832b06d76325/ | Papaya_big_606c |
| Papaya (Photoscanned) | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/23f107d3-8b90-427a-978a-dd8d36ca808c/ | Papaya_Photoscanned_c895 |
| Papaya (scan) | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f1daf916-9c15-4743-8507-ccb60b7df73e/ | Papaya_scan_99cb |
| Partridge Lifting Beam Pot | Liam Xee | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8dc0e067-e3a1-41db-a18c-a41f3617796c/ | Partridge_Lifting_Beam_Pot_b2af |
| plastic bottle gallon | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_bottle_gallon | plastic_bottle_gallon |
| Plastic Chair | abd3d | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ecf14869-2d56-456d-aa89-2bfad84a7537/ | Plastic_Chair_691b |
| Plastic Crates with Tangerines | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9c072935-d88c-436c-8718-dcf854df50fe/ | Plastic_Crates_with_Tangerines_7dcb |
| plastic thermos | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/plastic_thermos | plastic_thermos |
| Plastic watter bottle | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/34279138-326c-4668-81a6-e087e65ab406/ | Plastic_watter_bottle_a58d |
| pot enamel 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/pot_enamel_01 | pot_enamel_01 |
| propane tank | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/propane_tank | propane_tank |
| Rusty Gas Cylinder | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f0a061a1-0f28-4d6b-a45a-06aae4eb2b6e/ | Rusty_Gas_Cylinder_e7a7 |
| Rusty Metal Oil Barrel | Adeel afzal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/09dbb6e0-ee3d-41c6-a560-e5e260007d74/ | Rusty_Metal_Oil_Barrel_38f3 |
| Scanned coconut | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/cca7e2f2-9859-48c5-a6c9-6ae17c2e826f/ | Scanned_coconut_8dea |
| Shelf 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/Shelf_01 | Shelf_01 |
| Small burlap sack | Dovydas Alytas | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f4c332ba-c8b6-4309-adcc-4c45a08960dd/ | Small_burlap_sack_b162 |
| small lpg tank | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/small_lpg_tank | small_lpg_tank |
| Stack Of Wooden Logs | Dennis Hafemann | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/cd6bbf1c-1014-407d-b272-7775596e4caf/ | Stack_Of_Wooden_Logs_d0e3 |
| stationery supplies | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/stationery_supplies | stationery_supplies |
| steel frame shelves 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/steel_frame_shelves_01 | steel_frame_shelves_01 |
| steel frame shelves 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/steel_frame_shelves_02 | steel_frame_shelves_02 |
| steel frame shelves 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/steel_frame_shelves_03 | steel_frame_shelves_03 |
| Straw basket-01 | jhon maycon | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3fdd67f3-3f66-4605-a48e-e0a09373edf0/ | Straw_basket_01_36ba |
| Straw basket-02 | jhon maycon | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1645a3c8-a189-44e3-8281-386097111053/ | Straw_basket_02_9177 |
| strawberry chocolate cake | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/strawberry_chocolate_cake | strawberry_chocolate_cake |
| Strawberry crate | Matteo Pascale | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f204c6d1-bf36-4be2-a27c-26b42cffbd20/ | Strawberry_crate_82a7 |
| sweet potato | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/sweet_potato | sweet_potato |
| Tea Cup | Take Refuge TV | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/cfb32163-dc56-4826-a077-29a44d4745e6/ | Tea_Cup_1d80 |
| tea set 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tea_set_01 | tea_set_01 |
| vintage electric kettle | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/vintage_electric_kettle | vintage_electric_kettle |
| Vintage Wooden Chair | Matteo Pascale | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/85d08303-76c3-48e6-b52e-17a30fb1f584/ | Vintage_Wooden_Chair_3da2 |
| wicker basket 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wicker_basket_01 | wicker_basket_01 |
| wicker basket 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wicker_basket_02 | wicker_basket_02 |
| wooden cutting board | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_cutting_board | wooden_cutting_board |
| wooden display shelves 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/wooden_display_shelves_01 | wooden_display_shelves_01 |
| worn metal rack | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/worn_metal_rack | worn_metal_rack |
| yellow onion | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/yellow_onion | yellow_onion |

#### Street things (97)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Automatic Streets Bollard | Jetxon H | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/89e3f150-61a1-4876-91ff-779488f6601c/ | Automatic_Streets_Bollard_389e |
| Billboard | Vavrinec Foltan | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f29bf33e-53e0-49d4-b80c-4c574f0dbf7d/ | Billboard_93c2 |
| Black Garbage Bag | Adam Krhanek | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b9fd84e3-fc22-4baa-ae67-a33d030a94d6/ | Black_Garbage_Bag_4d56 |
| Blue Electric Motor | Gabriel Dobrachinski | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/5602c8ce-7713-43e7-9674-9e3935da49f6/ | Blue_Electric_Motor_dc5a |
| Brick | Matvey Sheyanov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8fde5a01-321c-434b-b2a5-0ac6781152c3/ | Brick_97e6 |
| Bricks | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/94a794b6-b708-459a-8671-9a18b0744288/ | Bricks_859f |
| Bus Shelter | vova12zx | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/2d861f27-13fa-4450-b8b0-cf7545551c58/ | Bus_Shelter_7f8a |
| cement bag | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/cement_bag | cement_bag |
| compost bag 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/compost_bag_02 | compost_bag_02 |
| compost bags | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/compost_bags | compost_bags |
| Concrete openwork plate road | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c4a17165-9561-4682-88b1-16030692ee62/ | Concrete_openwork_plate_road_42fd |
| Concrete Path Scan | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d3118b74-9298-450a-93f8-13f34b4346d4/ | Concrete_Path_Scan_2254 |
| concrete road barrier | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/concrete_road_barrier | concrete_road_barrier |
| concrete road barrier 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/concrete_road_barrier_02 | concrete_road_barrier_02 |
| covered car | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/covered_car | covered_car |
| Double dumpster bin | Flareworks Studio | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/06d62407-01f0-4160-82b7-e806f5787652/ | Double_dumpster_bin_d7c2 |
| Drain Photoscanned | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/a4144083-b4ed-40f3-aa94-01395474af12/ | Drain_Photoscanned_6f01 |
| Electric Box 02 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/22460df5-5edc-49aa-be6f-da00920b4f74/ | Electric_Box_02_cba4 |
| Electrical control panel | ALEX SAMUSENKO | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/b8a2332d-385f-4521-8b20-c07159cb4bb6/ | Electrical_control_panel_014e |
| fire hydrant | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/fire_hydrant | fire_hydrant |
| flood lights | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/flood_lights | flood_lights |
| Floor stone | Alexander Handjiev | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a220c933-75e1-44a9-a982-166a14a337dd/ | Floor_stone_5291 |
| French Urban Traffic Light (Rigged) | Volunick Volunick | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1ee63f4a-4b16-4ef3-8963-a1000ca9991f/ | French_Urban_Traffic_Light_Rigged_10b3 |
| Gravel path | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e94bf300-be55-4f46-8a12-5e6928330733/ | Gravel_path_dcad |
| Gravel Pathway 01 | Joshua Whitney | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/022c0418-2833-4610-864b-b62720262c03/ | Gravel_Pathway_01_cafa |
| Gravel road in village | Denys "DaPix" Ovchar | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/15435f67-0624-47a3-b487-68209f8a038b/ | Gravel_road_in_village_d3a5 |
| Ladder | Alexander Handjiev | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/5b7d3779-b9c8-4270-94a2-38b2b87b6bfe/ | Ladder_98eb |
| lateral sea marker | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/lateral_sea_marker | lateral_sea_marker |
| LED Work Light | LaboH | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a46ad288-314e-4bfd-bc7d-9e43dcff0523/ | LED_Work_Light_55bb |
| life jacket | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/life_jacket | life_jacket |
| lifebuoy | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/lifebuoy | lifebuoy |
| Manhole Cover 04 | The Doctor By Design | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3b1b1cfa-ec42-40f3-abf1-ea468062f437/ | Manhole_Cover_04_6fba |
| metal trash can | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/metal_trash_can | metal_trash_can |
| Metallic Waiting Bench | Dennis Hafemann | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9d0ac1b3-f20d-47d0-b1ab-e1b0d17b8bdc/ | Metallic_Waiting_Bench_6114 |
| modular electric cables | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_electric_cables | modular_electric_cables |
| modular electricity poles | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_electricity_poles | modular_electricity_poles |
| modular street seating | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_street_seating | modular_street_seating |
| modular wooden pier | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/modular_wooden_pier | modular_wooden_pier |
| No parking road sign | Dario Demi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/db87deb9-14a5-4c5d-84b8-8c3c6b0e874e/ | No_parking_road_sign_4ec5 |
| ocean buoy | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/ocean_buoy | ocean_buoy |
| Old Blue Box | Joshua Whitney | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/1491e0e6-36fe-4082-b45e-d75311c3dd70/ | Old_Blue_Box_cca7 |
| old tyre | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/old_tyre | old_tyre |
| Only straight road sign | Dario Demi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/fc66bc71-5bbe-4179-b5b7-bbca86be92e0/ | Only_straight_road_sign_f164 |
| Park Bench | Dal Roron | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3c855baf-ec36-4b48-aeb5-773f66fa4e0f/ | Park_Bench_0e35 |
| Parking Bollard | PBRPX | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/86bcc57f-08aa-4152-8b50-65137b9bb68f/ | Parking_Bollard_a515 |
| Parking Bollard | PBRPX | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/b53311f2-6f8f-4ee1-b3dc-5530d60fcd94/ | Parking_Bollard_7c30 |
| Pile of Junk (rubbish, debris) Photoscan | Tedd Šámal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a1648ce5-4a00-4b02-a653-be40fe6c312a/ | Pile_of_Junk_rubbish_debris_Photoscan_029d |
| power box 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/power_box_01 | power_box_01 |
| Public outdoor electic cabinet | Paweł Wałasiewicz | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/2069da13-ff4f-4e24-ad12-74b428798efc/ | Public_outdoor_electic_cabinet_1b65 |
| Realstic Debris Bucket | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/55ac2903-74fc-45d6-b44e-2ef7a4ea2460/ | Realstic_Debris_Bucket_1e77 |
| Roundabout road sign | Dario Demi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/979db82b-c175-426d-841d-013c5fe9c166/ | Roundabout_road_sign_6076 |
| rusted wheel rim 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rusted_wheel_rim_01 | rusted_wheel_rim_01 |
| rusted wheel rim 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/rusted_wheel_rim_02 | rusted_wheel_rim_02 |
| Scan abandoned corners of the street | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/ae1a80f2-0a40-446f-8eef-b213e6d0e886/ | Scan_abandoned_corners_of_the_street_8147 |
| Scan Manhole Cover Road | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/3621829d-4547-4b49-b6c2-c3608996e088/ | Scan_Manhole_Cover_Road_9378 |
| Scan Road Street | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/80335fe2-9b25-4c00-b1b6-2f490bb81dca/ | Scan_Road_Street_6d35 |
| Scan Stone sand pile | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/0ca8370d-fe5d-4428-9ac3-d0a18976a4bf/ | Scan_Stone_sand_pile_4f5e |
| Scan Street floor broken | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/1a847fa6-23ba-4674-b7fc-6ade729ca955/ | Scan_Street_floor_broken_5f40 |
| Scan Street green electrical box | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/32e76663-d245-4d9f-a614-c7b2645bdf44/ | Scan_Street_green_electrical_box_1723 |
| Scan Street old floor | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/e67b7c9d-f62a-4692-b39a-9804c9efdfbe/ | Scan_Street_old_floor_577c |
| Scan street road | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/2c7a96fd-6e96-411e-9a95-108117484c1c/ | Scan_street_road_35c3 |
| Scan Street road | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/b6906fe1-866f-49f5-8a0e-28e65e41299f/ | Scan_Street_road_1a49 |
| Scan Street Road Block | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/fca42f96-27b3-4fb5-9fde-a7cbe38fc8fc/ | Scan_Street_Road_Block_35d9 |
| Scan Street road broken | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/3d7508af-116f-477a-90d1-81ecff1a6ccd/ | Scan_Street_road_broken_b495 |
| Scanned Broken Brick Fragment | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8eb00fca-ecac-4ca0-916b-dee5468b697c/ | Scanned_Broken_Brick_Fragment_4fc7 |
| security camera 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/security_camera_01 | security_camera_01 |
| security camera 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/security_camera_02 | security_camera_02 |
| security light | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/security_light | security_light |
| standing chalkboard 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/standing_chalkboard_01 | standing_chalkboard_01 |
| Stone Paving Walkway | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9c14adcc-6bf9-48ec-af67-1a6ac411ea35/ | Stone_Paving_Walkway_e05b |
| Stop road sign | ALEX SAMUSENKO | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f05b07cb-87b3-4142-87f5-165a5d05c2d3/ | Stop_road_sign_1ed8 |
| Street bench | Patryk Zemsta | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3e16f49d-96c7-4777-929b-57a11b0b6c75/ | Street_bench_3f7d |
| Street bench | Patryk Zemsta | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c39a8008-a2bd-4828-8ee0-de9c07559cba/ | Street_bench_2b24 |
| street lamp 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/street_lamp_01 | street_lamp_01 |
| street lamp 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/street_lamp_02 | street_lamp_02 |
| Street Light | Vovanchic335 Hlebusenko | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/56928ecf-bd5a-4062-91a5-a25aaaf71890/ | Street_Light_92dd |
| Street Light 03 | Geffi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/218cf7b2-677e-4188-b40f-162fa3039696/ | Street_Light_03_e106 |
| Street Light Pack | Zuhaib Khoso | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/8356b020-1297-4647-9251-4585ccaa8b4a/ | Street_Light_Pack_e60d |
| Street shaft | Alexander Handjiev | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/d32347d1-5e54-4487-8d2b-fff015974259/ | Street_shaft_97d6 |
| Street Sign (Photoscanned) | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/14cc110e-55c2-4902-ae20-02ad5cde4f24/ | Street_Sign_Photoscanned_2593 |
| Street/Park Lamp | Raul Camilov | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a64917f2-f1b9-4b96-9ee4-699242fa7abe/ | Street_Park_Lamp_fe41 |
| Street/Traffic Cone | Seatla Morake | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/4165ef1f-6669-44d4-b15e-6f36e48101ed/ | Street_Traffic_Cone_f395 |
| Thin Transformer Box | Andrew Crook | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/b818a0ca-0fae-495b-9b3b-6983dd19d3b7/ | Thin_Transformer_Box_f890 |
| Traffic Cone (Photoscanned) | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/c476aac0-44af-4dcf-b110-b48aca461084/ | Traffic_Cone_Photoscanned_6a3d |
| Traffic Cone (Photoscanned) | Nik Kottmann | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/4aec6ae7-3b6f-4888-90ec-2e77f890c223/ | Traffic_Cone_Photoscanned_1acf |
| Traffic Cones | ARYON | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c80f3f9f-8af6-4039-ae54-2025492ed468/ | Traffic_Cones_4933 |
| trashbag | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/trashbag | trashbag |
| Two direction road sign | Dario Demi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1e51a791-7aee-402b-9781-565798b9299a/ | Two_direction_road_sign_d95f |
| utility box 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/utility_box_01 | utility_box_01 |
| utility box 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/utility_box_02 | utility_box_02 |
| Vintage Victorian Street Bench | Davide Tirindelli | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/660c0f2b-cc1c-4966-8d0a-263dac7db3b5/ | Vintage_Victorian_Street_Bench_5b75 |
| Waiting Bench Chair | Klo Works | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6a8e2480-7c01-48aa-aa0e-e63581c86c54/ | Waiting_Bench_Chair_0ba3 |
| water manhole cover | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/water_manhole_cover | water_manhole_cover |
| WetFloorSign 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/WetFloorSign_01 | WetFloorSign_01 |
| Wood Park Bench | Calvin Serrano | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ef95911f-84f1-4d5e-8d09-8e088fbe1eac/ | Wood_Park_Bench_b060 |
| Wooden Barricade | Mr. Naseriyan | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/37dde6fa-b763-4bfd-a7a2-00b77b9b5883/ | Wooden_Barricade_04b9 |
| Wooden Scaffolding Platform | Tedd Šámal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/65546fed-acdd-44cf-b16e-ba6db7e4ba3a/ | Wooden_Scaffolding_Platform_0d03 |

#### Trees (50)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Ahorn tree | Blendkit Community | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/608b63e1-a9c0-411a-b2ef-530c68016529/ | Ahorn_tree_4a6c |
| Ahorn tree | Blendkit Community | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/9b0f6bb0-40a2-47a1-86cb-b5f52f36e2a8/ | Ahorn_tree_6b36 |
| Ahorn tree midsize | Blendkit Community | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/3c56a855-2e95-400d-83d4-db4590a308bf/ | Ahorn_tree_midsize_185b |
| Ancient Tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/41ddb6f1-12b3-4cf8-a888-7f5a5cc37233/ | Ancient_Tree_ff0f |
| Apple Tree | Tomasz Czerniak | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f30ec10e-3322-4651-8685-b30f4c7bba0c/ | Apple_Tree_8e4e |
| Areca palm | Ken Xie | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/169224b1-0502-42b0-a655-dfe41773562b/ | Areca_palm_941e |
| Artificial Banana Tree 150 cm | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1b71b71f-76cf-4a1d-95c7-7ac5197b5474/ | Artificial_Banana_Tree_150_cm_deb6 |
| Artificial Banana Tree 160 cm | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f677ac0e-9e45-46a6-8f57-dec2895b25fd/ | Artificial_Banana_Tree_160_cm_8224 |
| Artificial palm Areca 170 cm | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f1a88640-22e0-4fc6-afb7-e8519d788bcb/ | Artificial_palm_Areca_170_cm_7013 |
| Artificial palm Areca 225 cm | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/bf18fb5c-5881-453f-bd26-03173ab9462f/ | Artificial_palm_Areca_225_cm_77b2 |
| Artificial tree Ficus 110 cm | Samuel Slávik | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/c9276943-0a57-4764-b223-4c831b6c9c07/ | Artificial_tree_Ficus_110_cm_c214 |
| Bamboo Trees | Jan Hecl | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e34268db-e1a9-4750-953f-577e6f00ae6c/ | Bamboo_Trees_2075 |
| Banyan Tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/2333777f-28dc-455c-8c63-5f6a5f2695eb/ | Banyan_Tree_3f7e |
| Banyan Tree Trunk with Roots | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/7d0ab8c6-6b71-46db-968c-aaedc0bf1382/ | Banyan_Tree_Trunk_with_Roots_d155 |
| Bent Coconut Palm Tree | Haseeb Ahmed | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/29ae795b-7dd3-41f2-9bc8-49f67234e805/ | Bent_Coconut_Palm_Tree_4a6c |
| Big tree | Russo 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/5381c501-6687-4f34-8351-9c0c9a410576/ | Big_tree_937d |
| Bush | Russo 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ca9eb232-bae4-43dd-ae69-4cea90b95a70/ | Bush_d4f4 |
| dead tree trunk | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dead_tree_trunk | dead_tree_trunk |
| dead tree trunk 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/dead_tree_trunk_02 | dead_tree_trunk_02 |
| Fallen 3D Scanned tree 5.5m long | Nobody | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/52528d6e-7235-4db6-a608-b246837fa32d/ | Fallen_3D_Scanned_tree_5_5m_long_6c0b |
| Fallen Tree Branch Scan | GL3D Gabriela Linhares | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/be7032a3-30ac-44cf-8f23-1b3ea9f175aa/ | Fallen_Tree_Branch_Scan_db3b |
| Ficus Concinna Bonsai Pruned010 | Pandora Land | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/0db80aea-361f-408f-9a08-f6231e1fffa1/ | Ficus_Concinna_Bonsai_Pruned010_2c60 |
| Forest Tree | Bipro Fx | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/61c8dbea-66e4-4d3c-bddc-e0593f4b3266/ | Forest_Tree_1734 |
| Fruit Tree Amygdalus Persica Peach | Pandora Land | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/cceefaeb-9b3e-408d-82fa-cff3fcb7fd01/ | Fruit_Tree_Amygdalus_Persica_Peach_6233 |
| Gaint Roots Tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/9fb9442a-cacd-4629-a748-8abd23e2f170/ | Gaint_Roots_Tree_a4ef |
| island tree 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/island_tree_01 | island_tree_01 |
| island tree 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/island_tree_02 | island_tree_02 |
| island tree 03 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/island_tree_03 | island_tree_03 |
| jacaranda tree | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/jacaranda_tree | jacaranda_tree |
| Large Tree Trunk with Buttress Roots | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d028ad8a-d58f-4228-bcb7-43ad21a9d808/ | Large_Tree_Trunk_with_Buttress_Roots_6d97 |
| Model: Plant set | Arsha Flora | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/09184680-4ca3-4e36-8178-afa23ad1b00e/ | Model_Plant_set_251b |
| Multi Stemmed Tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/40b7f8ef-af9e-4459-a964-88aaaad250e7/ | Multi_Stemmed_Tree_6b6f |
| Oleander tree | Tomasz Czerniak | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/1f946d37-677c-4012-a7b1-157843933532/ | Oleander_tree_6f3e |
| Palm Lily Cordyline Petiolaris Tall2 | Pandora Land | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/f83f378e-d184-4ad9-a01d-575fb7c3b9f3/ | Palm_Lily_Cordyline_Petiolaris_Tall2_8694 |
| Palm tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3ba3d2cc-07bd-46dd-ae3a-0fe65f7a4963/ | Palm_tree_1ebb |
| Palm Tree Medium Dense | Amanpreet Bajwa | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/a0afd1bf-1b58-4123-b197-b5f90d239097/ | Palm_Tree_Medium_Dense_f9c6 |
| Palm Tree Trunk | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/60e1f0bb-ed0c-499f-9ae9-30a2efbd49d0/ | Palm_Tree_Trunk_0268 |
| Plant | Arsha Flora | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/84a426c3-0727-4cb3-9618-fc7aafcc0f84/ | Plant_7185 |
| Rotted Tree Stump with Moss | Silas Fuchs | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3c6ba26e-823a-43c8-b63d-45fc1265383b/ | Rotted_Tree_Stump_with_Moss_dee1 |
| Scan Old Tree | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/36bf3e6f-6faa-445b-bb6c-995cf174b6bb/ | Scan_Old_Tree_6fa2 |
| searsia burchellii | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/searsia_burchellii | searsia_burchellii |
| searsia lucida | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/searsia_lucida | searsia_lucida |
| Simple Bamboo Plant | Davide Tirindelli | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/84ec4b0f-e300-4e5d-88c8-2ab0182b50cd/ | Simple_Bamboo_Plant_845e |
| Tree | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/35eb626a-986a-44de-9455-1cfcd4d63fcb/ | Tree_feb8 |
| Tree for forest | Russo 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/eb4edfdf-37dc-46ea-a212-4b98959b6455/ | Tree_for_forest_7935 |
| tree small 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tree_small_02 | tree_small_02 |
| tree stump 01 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tree_stump_01 | tree_stump_01 |
| tree stump 02 | Poly Haven | CC0 (free for everything) | https://polyhaven.com/a/tree_stump_02 | tree_stump_02 |
| Tree Trunk Log | REAL SCANS | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3e6d04c9-afaf-4021-8eac-ec82f31018cb/ | Tree_Trunk_Log_f1ad |
| Tree with Vines | Calvin Serrano | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/e382c3e4-700d-4a89-9750-05e48878bd31/ | Tree_with_Vines_86b7 |

#### Vehicles (20)

| Model | Maker | Licence | Link | Folder |
|---|---|---|---|---|
| Bicycle | Rushabh Doshi | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/78d494c7-2841-4f01-b84c-1a80625a3490/ | Bicycle_281e |
| Black Jeep | Adeel afzal | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/d1056cde-fb5d-4ca4-9331-fbb72aaf2a76/ | Black_Jeep_aab8 |
| Blue Bicycle | Salman Ramezani | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/78f9edc6-f820-4803-8541-d8c268363d1c/ | Blue_Bicycle_ef77 |
| Customized Vespa | Duy Ngo | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/3abc4e19-77e0-49f1-ac00-9eee67249124/ | Customized_Vespa_9700 |
| Excavator caterpillar 323d | Hamid Bairouk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/909d84f9-6993-4051-93f1-0c6e378cf15b/ | Excavator_caterpillar_323d_6d01 |
| Michelin Truck Tire | Sebastian Villanueva | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/6cb27483-755a-4f5e-87f7-c66d56ccd51a/ | Michelin_Truck_Tire_367b |
| Neoplan Skyliner bus | Hamid Bairouk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/a45fd4c9-909e-4aa8-a7f2-6e51f94eaa32/ | Neoplan_Skyliner_bus_a30c |
| Piaggio VESPA 125 GTR (1974) scooter | Mesk911 | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/73ac8bf6-c4bf-4314-acd5-dc448b769c79/ | Piaggio_VESPA_125_GTR_1974_scooter_0281 |
| Pink city bicycle | Kin Chen | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/fd1ba44f-023a-4df6-9c4a-07eccd991fc4/ | Pink_city_bicycle_4c1a |
| Scan Rail 02 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/140cde37-450f-46e0-8788-151b043c045b/ | Scan_Rail_02_79f3 |
| Scan Railway Transformer 02 | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/caa25aa7-1883-4b1f-ab54-ae729b05d96f/ | Scan_Railway_Transformer_02_e78b |
| Scan Railway turnstile | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/32db9d09-cc60-4ab7-8ca3-3653fce20329/ | Scan_Railway_turnstile_c162 |
| Scan Train Warning Lights | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/1948a1f7-9dec-42af-8f73-c3f340596f80/ | Scan_Train_Warning_Lights_e687 |
| Scooter | Russo 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/75b5cfa5-b8af-49da-a973-12697bfe74ba/ | Scooter_79f3 |
| Scooter | Fasolka 3D | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/0c6727e0-99f7-4e22-ac3f-4207b0bca0cb/ | Scooter_c3c7 |
| Train Station Steps | Free poly | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/15d32747-42e0-4425-934e-a75f70ab6d22/ | Train_Station_Steps_715e |
| Train Tracks | Aidan Sanderson | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/5b47b9a3-e224-4cbc-992b-a42b75dd9c22/ | Train_Tracks_aacc |
| Vintage Bicycle | Theo Müller | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/ad1542d4-2e1d-4876-8443-e2e98965f60a/ | Vintage_Bicycle_3278 |
| Wheel loader | Hamid Bairouk | BlenderKit Royalty Free (games allowed, do not pass the model on) | https://www.blenderkit.com/asset-gallery-detail/56f2bf10-0a16-4149-9e78-4854b88b798c/ | Wheel_loader_2dd3 |
| Wooden Canoe | OuterSpaceSimon | CC0 (free for everything) | https://www.blenderkit.com/asset-gallery-detail/289b6189-9a22-4f31-8f0b-5fabf64e5d81/ | Wooden_Canoe_a6a3 |

#### Sketchfab (24 Dec 2026): 40 models
Vehicles, animals, carts, temple towers, boats and small things in the folder `Sketchfab`. Makers, links and licences (CC BY 4.0, one CC0): `../assets/CREDITS.md`, section "New free models (24 Dec 2026)". Models whose maker marks them "NoAI" are not here.

</details>

---

<div align="center">

<strong>A home, a city, four days and a lot of patience.</strong>

<br><br>

<a href="#picture-tour">See the pictures</a> &nbsp;·&nbsp;
<a href="#how-the-development-went">Read the story</a> &nbsp;·&nbsp;
<a href="#build-the-game-again">Build it again</a> &nbsp;·&nbsp;
<a href="#mangalore-simulator">Back to top</a>

<br><br>

<sub>Mangalore Simulator · NorthernSky City, Mangaluru · Beta for testing · December 2026</sub>

</div>
