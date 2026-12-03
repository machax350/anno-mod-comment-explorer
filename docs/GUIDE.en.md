# User guide — Anno Mod Comment Explorer v0.1

[English README](../README.md) · [日本語](GUIDE.ja.md) · [Deutsch](GUIDE.de.md)

## Install and launch

Open Windows Terminal and run `py -3 --version`. If you have Python 3.10 or newer, keep it. Otherwise install the [Python install manager](https://www.python.org/downloads/windows/), reopen Terminal and run `py install` to install a regular desktop runtime. Run `py -m tkinter` and close the small test window.

Right-click the distribution ZIP and select **Extract All**. On GitHub you can also use **Code → Download ZIP**. Keep the Python files together with START.bat and the docs folder. Double-click **START.bat** and select **English** at the top.

## Try the demo

Enable **Offline demo**. The creator field becomes **Demo Studio**. Choose a game, load mods, leave **All mods** selected and find comments. Each game contains two invented mods. The default filters show six of eight fictional comments. Disable the thanks filter to see all eight. Demo rows have no external links.

## Get your own credentials

1. Disable the demo. Choose **Get API key** to open the [mod.io access page](https://mod.io/me/access) and sign in to your personal account.
2. Find API Access / API Key. Read the applicable terms and generate or display your read-only API key. If asked about its purpose, identify this tool and explain that you are reviewing feedback on Anno mods.
3. Copy **API Path** and **API Key** into their respective fields. API Path is the connection address, for example `https://u-123.modapi.io/v1`. This was called “API URL” in the prototype. API Key is the secret string. An OAuth token is unnecessary.
4. Enter the key locally each session. Keep it out of files, screenshots, chats and GitHub issues. If exposed, notify mod.io and replace the key through your account.

## Search, read and export

Choose a game and enter the creator’s exact display name or numeric user ID. Select **① Load mods**. Use the numeric ID to distinguish identical display names. Only mods owned by that account are included. Contributions to another account’s mod do not count. Choose one mod or all the listed mods.

Enter both dates as YYYY-MM-DD or select the last 7, 30 or 90 days. Both dates are inclusive in Japan Standard Time (UTC+9). The last seven days include today and the preceding six calendar days. Select **② Find comments**. Run it again after changing the selected mod or dates. Cancel retains rows from mods already processed.

The keyword matches any part of the comment text, mod name or poster’s name, ignoring case. The thanks filter recognizes a short list of exact phrases after normalizing punctuation and case. “Thanks, but the door is broken” stays visible. A star marks the mod owner. Turning off **Include creator replies** hides only replies by that owner. Standalone posts remain visible.

Select a row to read the full comment and its parent when available in the retrieved period. **Open original** opens the mod page with the comment ID. If the browser does not jump to the comment, look under Discussion and match the text, name and date. Export saves only visible rows in the current order. CSV uses UTF-8 with BOM and prefixes formula-like cells with an apostrophe.

## Troubleshooting

| Symptom | What to check |
|---|---|
| BAT closes or Tk is missing | Open Terminal in the extracted folder and run `py -3 comment_explorer.py`. Check the Python version and Tk as above. |
| HTTP 400 / 401 / 403 / 404 | Check the Path and Key belong together. For 401 check the key, for 403 check game or comment access, for 404 check that the mod is still public. |
| HTTP 429 or a long delay | Wait before trying again. The client respects Retry-After and stops the search for a long delay. |
| Nothing found | Check the game, display name or numeric ID, and dates in JST. Clear the keyword, show thanks and include replies. |
| Incomplete results | Check the mod names and HTTP codes shown. Export contains only retrieved rows that pass the filters. |
| CSV locked or all fields in one column | Close the file in Excel or choose a writable folder. In Excel use Data → From Text/CSV, UTF-8, delimiter comma. |

## Verification and terms

On 3 December 2026 the Linux/Python 3.12 tests exercised the Tk demo for both games, all-mod and single-mod selections, all three languages, mock API handling and CSV bytes. On Windows, a user verified the Anno 1800 demo filter (six to eight visible comments), live comment retrieval and CSV export. All 24 exported records parsed into ten columns. The user confirmed that Excel displayed the Cyrillic comment text. On Windows, the user also retrieved a live Anno 117 comment and reached that specific comment via Open original. Navigation to a specific Anno 1800 comment and launch via START.bat still need confirmation. For each game choose one mod with a known comment and a date range containing it. Compare the poster, text, reply, original page and exported CSV. Run the local tests with `py -3 -m unittest -v` from the extracted folder.

Sections 3.3–3.5 of the API Access Terms cover attribution, rate limits and the prohibition on scraping. Limit searches to the feedback you need. Do not automate collection or republish comments. No individual clearance has been obtained for cross-mod searching and CSV export. Section 14.1 lists a contact for clarification before publication. This free, unofficial hobby project was developed with AI assistance. Updates and support are not guaranteed. Use for harassment or personal attacks is prohibited.

[REST introduction](https://docs.mod.io/restapi/introduction) · [API reference](https://docs.mod.io/restapiref/) · [API Access Terms](https://mod.io/legal/apiterms) · [Terms of Use](https://mod.io/legal/terms) · [Privacy](https://mod.io/legal/privacy) · [Acceptable Use](https://mod.io/legal/aup)
