# IP & Trademark Desensitization Map (Unlicensed Alt-Brick Products)

Use `--desensitize-ip` when optimizing catalogs containing **unlicensed** automotive, entertainment, or franchise brick sets. Never use intentional misspellings (e.g., `Ferari`, `Masarati`, `Lambo`), which worsen willful-infringement exposure. Use natural **Origin + Era/Powertrain + Body Style** descriptors modeled on `mouldkingcorp.com` and `minibricks.com`.

## 1. Hard Brick Brand Trademarks
| Original | Safe Replacement |
|---|---|
| `LEGO` / `LEG0` / `乐高` | `Brick` / `Building Block` |
| `Technic` (flag when strict) | `Mechanical` / `Engineering` / `Scale Model` |

## 2. Automotive & Motorcycle Brands / Models
| Original Name | Safe Descriptive Replacement |
|---|---|
| `Maserati GranTurismo` | `Italian Grand Tourer Sports Car` |
| `Lamborghini Aventador SVJ` | `Italian V12 Flagship Hypercar` |
| `Lamborghini Urus` | `Italian Performance Luxury SUV` |
| `Lamborghini V12` | `Italian V12 Supercar` |
| `Lamborghini` | `Italian Supercar` |
| `Ferrari Daytona SP3` | `Italian V12 Targa Hypercar` |
| `Ferrari Purosangue` | `Italian V12 Luxury SUV` |
| `Ferrari 599XX Evo` | `Italian V12 Track Race Car` |
| `Ferrari FXX-K V2` | `Italian Hybrid Track Hypercar` |
| `Ferrari SF90` | `Italian Hybrid Supercar` |
| `Ferrari SP3` | `Italian V12 Hypercar` |
| `Ferrari F1 Car` | `Italian Open-Wheel Race Car` |
| `Ferrari` | `Italian Supercar` |
| `McLaren P1 GTR` | `British Hybrid Track Hypercar` |
| `McLaren Sabre` | `British Limited Hypercar` |
| `McLaren F1 Car` | `British Open-Wheel Race Car` |
| `McLaren` | `British Hypercar` |
| `Porsche 917` | `Classic Endurance Race Car` |
| `Porsche 911` | `German Rear-Engine Sports Car` |
| `Porsche` | `German Sports Car` |
| `Mercedes-Benz G-Class` / `G700` | `German Luxury 4x4 Off-Road SUV` |
| `Mercedes-Benz 280 SL` | `Classic German Roadster Convertible` |
| `Mercedes-Benz` / `AMG GT-R` | `German Performance GT` |
| `Audi R8` | `German V10 Supercar` |
| `Audi RS6` | `German Performance Wagon` |
| `BMW M4 GT3` | `German GT3 Endurance Race Car` |
| `BMW X6` | `German Performance Coupe SUV` |
| `BMW` | `German Performance Car` |
| `Rolls-Royce Cullinan` | `British Ultra-Luxury SUV` |
| `Rolls-Royce Boat Tail` | `British Bespoke Luxury Convertible` |
| `Rolls-Royce` | `British Luxury Car` |
| `KTM GTR` | `Track-Focused Lightweight Supercar` |
| `Kawasaki H2 SX SE` | `Supercharged Sport Touring Motorcycle` |
| `Mazda RX-7` | `Japanese Rotary Sports Coupe` |
| `Mazda 787B` | `Japanese Le Mans Rotary Legend` |
| `Camaro` | `American V8 Muscle Coupe` |
| `Dodge Police Car` | `American Muscle Police Cruiser` |
| `Ram Police Car` | `Heavy-Duty Pickup Police Truck` |
| `1950 Mercury Coupe` | `1950s Classic American Custom Coupe` |
| `F1` / `Formula 1` | `Open-Wheel Formula` |

## 3. Entertainment, Movie, Book & Gaming IPs
| Original Name | Safe Descriptive Replacement |
|---|---|
| `Harry Potter Bookend` | `Wizard Academy Bookend` |
| `Gryffindor Common Room` | `Crimson Lion Dormitory Common Room` |
| `Ravenclaw Common Room` | `Blue Eagle Tower Common Room` |
| `Slytherin Common Room` | `Emerald Serpent Dungeon Common Room` |
| `Hufflepuff Common Room` | `Golden Badger Basement Common Room` |
| `Buckbeak the Hippogriff` | `Winged Hippogriff Fantasy Creature` |
| `Lord of the Rings Bookends` | `Middle-Earth Inspired Fantasy Bookends` |
| `Black Pearl` | `Cursed Ghost Pirate Ship` |
| `Queen Anne's Revenge` | `Crimson Captain Pirate Warship` |
| `Flying Dutchman` | `Phantom Ghost Pirate Ship` |
| `Dale's RV` | `Apocalypse Survivor Camper RV` |

## 4. Handle / URL 301 Redirect Rule
- **Never overwrite `Handle` blindly during a routine Shopify CSV re-import** — Shopify treats a changed `Handle` as a **brand-new product**, leaving duplicates and breaking live URLs/backlinks.
- Instead, output a separate **`IP残留与301重定向清单`** sheet containing suggested `Redirect from` (`/products/<old-handle>`) → `Redirect to` (`/products/<new-safe-handle>`) so the merchant can execute clean Handle migrations + Shopify URL Redirects when ready.
