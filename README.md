# Homestuck Bundler

This tools creates 4 .epub files from the Unoffical Homestuck Collection bundle. It downloads the Unoffical Homestuck Collection bundle, extracts it, and builds 4 seperate epub files, split by arc.

## Usage

1. Download all the modules in requirements.txt
2. Run main.py
3. Wait for it to finish
4. You now have 4 .epub files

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

I had made some cover art, but I accidentally deleted it. To add your own, just create an image for each arc and place them in the assets/ directory, with the name cover-%i.jpg, where %i is the number of the arc.

## References

If you want the full experience, just go read homestuck at https://homestuck.com.

This project is not affiliated with Homestuck.