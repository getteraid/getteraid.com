# getteraid.com

The website of Getteraid. The setup file is `Getteraid-Setup-v1.4.0.exe`.

The page uses the [Inter](https://rsms.me/inter/) typeface, under the license in `inter-license.txt`.

The French and Spanish pages are made from `index.html` by `translate.py`. Run it after each change.

For a new version, prepend an entry in history.json and add translations to HISTORY
in translate.py. Use New, Improved or Fixed for each change. Update the download
and latest.json together, then run python translate.py to rebuild the translated
homepages and all three release archives. The archives share releases/archive.css.

The generator checks the installer checksum and uses latest.json and history.json
for links, software metadata and publication dates. Run it in the Git checkout before
committing to update sitemap dates for modified HTML. The IndexNow workflow verifies
the committed output and waits for production before submitting all six URLs to Bing.
The root verification text file must stay public. Rerun the workflow if deployment is delayed.
