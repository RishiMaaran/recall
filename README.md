# recall

Search everything you and your coding agent have ever said to each other.

![Searching for nginx timeout finds the session where it was fixed](preview/recall.gif)

I kept solving the same problem twice because the answer was buried in an old [omp](https://github.com/can1357/oh-my-pi) chat. `recall` indexes all of them, plus your shell history, and searches in one go. It is one Python file with no dependencies and it never goes online.

## Try it

This runs on a few made-up chats, so you don't need omp:

```bash
git clone https://github.com/RishiMaaran/recall && cd recall
python3 demo.py nginx timeout
```

To use it on your own chats:

```bash
install -m 755 recall ~/.local/bin/
recall nginx timeout
```

## What it does

| Command | Result |
| --- | --- |
| `recall nginx timeout` | Search prompts, answers, commands and their output |
| `recall --sessions postgres` | One result per chat |
| `recall -c` | Where you left off last time |
| `recall -c auth refactor` | A short summary to paste into a new chat |
| `recall --show 7c1e02` | Replay a chat from start to finish |
| `recall --brief ~/api` | The story of a project across all its chats |
| `recall --since 7d --tool bash docker` | Only commands from the last week |

Add `--json` to a search to use it in a script.

## How it works

Chats go into a SQLite full-text index at `~/.local/share/recall/index.db`. Each run reads only the files that changed. Results are ranked by match, then nudged toward recent chats and toward things you typed yourself.

The index is a plain, unencrypted copy of your chats, so don't sync it anywhere public.

MIT
