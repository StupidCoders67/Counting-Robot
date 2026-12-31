# Counting-Robot

A Discord counting bot. Type the next number in a channel; each count is saved per channel and persists when the bot restarts.

- Counting starts at `1`.
- The same person cannot count twice in a row.
- Sending the wrong number resets the count and deletes the invalid message.
- `$count` shows the current count.
- `$resetcount` resets the current channel (requires Manage Server).
- `$setcount <number>` sets the current count (requires Manage Server).

Set `DISCORD_TOKEN` in a `.env` file and run `python main.py`.