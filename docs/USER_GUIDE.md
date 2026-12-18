# Kizuki 気づき – User guide (v1)

Kizuki tells you what in Teams needs you, without opening any chat. It reads only the chat list on
the left of Teams: each chat's name, latest message and time. It never clicks or types in Teams, so
nothing is marked as read. Everything stays on this PC, encrypted.

## Install (once)

1. Copy the whole `kizuki` folder to your PC, including the `wheels` folder.
2. Install Python 3.12 if it isn't installed.
3. Double-click **Setup.cmd**. It installs only from the `wheels` folder; nothing is downloaded.

## Start

Double-click **Kizuki.cmd**. Kizuki opens a window and puts its icon in the system tray (bottom right).
Closing the window keeps Kizuki running in the tray. To stop it, right-click the tray icon → **Quit**.

The first time, **Set up Kizuki** runs five checks. If one fails, it says what to do; fix it and
choose **Check again**. Add every way colleagues write your name (for example `Gokul`, `ゴクル`), so
Kizuki can spot @mentions. Then choose **Finish**.

## Brief me

Press **Ctrl+Alt+B** anywhere, choose **Brief me**, or use the tray menu. In about 2 seconds Kizuki
reads the chat list and sorts new messages into:

- **Now**: needs you soon (for example an @mention, or a VIP with an urgent word).
- **Today**: worth answering today (a 1:1 chat, a request such as 確認 or お願い).
- **FYI**: everything else that's new.

Each card shows who, where, the latest message and why it was put there. The tray icon shows a red
dot when something is in **Now**.

Kizuki can only see the chats that Teams currently has loaded (about the top 20–25). If the top of
your chat list isn't showing, a yellow note says so: scroll Teams' chat list to the top and Brief me
again. Kizuki never scrolls Teams for you.

## A card in detail

Click a card to see:

- **Why** it was ranked, with the points for each rule and the total score.
- **How often** this person messages you (approximate).
- **Wrong priority?** Tell Kizuki where it should have gone. Your rules don't change by themselves.
- **Add to VIP**, **Add to ignore list**, **Mark as handled**.
- The **raw chat-list text** exactly as Kizuki read it.

## Ask

Type in **Ask about Teams** at the top and press Enter, for example:

- What needs me?
- Anything urgent today?
- Unread?
- 田中さんから何か来てる？ / 見積について

Kizuki answers from the chat list it last read. There is no AI in v1: it understands names, keywords,
"unread", "urgent", "today" and "needs me". Brief me first if you haven't yet.

**Show in Teams** draws a blue box around that chat in Teams for 6 seconds. The box lets clicks pass
through: click the chat in Teams yourself when you're ready. If the chat is off-screen, Kizuki says
how many rows up or down it is. If Teams is minimised or behind other windows, it asks you to bring
Teams forward first.

## People & channels

- **Who messages you**: people and chats by approximate messages in the last 7 days. **Make VIP**.
- **Lists**: VIP (+30), Ignore (−100), urgent keywords (+25: 至急, 急ぎ, 今すぐ, urgent, asap),
  request keywords (+15: 確認, お願い, 期限, 今日中, deadline). Add or remove entries.
- **Rule points**: **Edit points** to change them. Now at 60+, Today at 20+.
- **Test on recent items** shows how your last 50 items would sort with today's rules. It changes nothing.

Changes apply from the next Brief me.

## Settings

- **Brief me hotkey**: **Change**, then press the new keys (Ctrl, Alt or Win plus a letter, digit,
  Space or F1–F12). If another app already uses it, Kizuki keeps the old one and tells you.
- **Your names for @mentions**.
- **Pause Kizuki**: stops scans and turns the hotkey off until you choose **Resume**.
- **Teams**: the result of the last read; **Check again**.
- **Keep items for**: 1–365 days (default 30). Older items are deleted at the next scan.
- **Open folder**: where your data is (`%LOCALAPPDATA%\Kizuki`).
- **Clear all data**: deletes every item, list and setting. It asks first and can't be undone.
  Teams is not affected.

## When something is wrong

| Kizuki says | What to do |
| --- | --- |
| Teams isn't open | Start Teams, then Brief me again. |
| Teams is signed out | Sign in to Teams yourself. |
| Kizuki can't see the chat list | Show the Chat list in Teams, then try again. |
| Message previews are off | Turn message previews back on in Teams' settings, then Check again. |
| Teams has changed | Teams' layout changed; Kizuki won't guess. Report it. |
| Blocked by security software | Ask IT before trying again. |
| The hotkey does nothing | Another app took it: change it in Settings. |
| Quit took a long time and Kizuki closed itself | Kizuki ends itself if quitting takes over 20 seconds. Settings › Open folder: if `exit-hang.log` there has text in it, send that file to the developer. It holds no chat text. |

## What Kizuki never does

Open a chat or channel · click, type or scroll in Teams · bring Teams to the front · send anything off
this PC · keep screenshots.
