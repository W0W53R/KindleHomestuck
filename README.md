# KindleHomestuck

This tools creates 4 .epub files from the Unoffical Homestuck Collection bundle. It downloads the Unoffical Homestuck Collection bundle, extracts it, and builds 4 seperate epub files, split by arc.

## Usage

0. Download all the modules in requirements.txt
0. Download the Asset Pack from https://storage.homestuck.com/uhc/assets.zip and place it (named "assets.zip") in the same folder as main.py
0. Run main.py
0. Wait for it to finish
0. You now have 4 .epub files

## Splits

The 4 epub files are split according to these guidelines:
| File Name | Acts |
|-|-|
| Homestuck - Part 1.epub | Acts 1 - 4 |
| Homestuck - Part 2.epub | Act 5 Act 1 - Intermission 2 |
| Homestuck - Part 3.epub | Act 6 Act 1 - Act 6 Intermission 5 |
| Homestuck - Part 4.epub | Act 6 Act 6 Act 1 - Credits |

## Animated Pages

I wrote this tool to generate files for Kindle, so it handles the animated pages differently. An animated page, instead of being contained in the .swf file, just is encoded as a QR code to the relavent page on https://homestuck.com.

## Problems

Pages that split into multiple routes don't encode each route as a link, so each route must be traversed somewhere else. Luckily, each of these pages uses a .swf file to do that.

## Cover Art

I stiched together some cover art from the comic, using the reoccuring theme of introducing each player in their bedroom. It is located in resources. If you want to replace it, go ahead.

## References

If you want the full experience, just go read homestuck at https://homestuck.com.

This project is not affiliated with Homestuck.