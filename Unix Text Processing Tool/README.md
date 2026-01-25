# Unix Text Processing Tool

A Bash script that wraps common Unix text utilities (`wc`, `grep`, `awk`, `sed`) into a single command-line tool.

## Author
Kiaan Doolabh

## Usage

```bash
./text_tool.sh [option] [filename] [arguments]
```

## Options

- `-l` — Count lines
- `-w` — Count words
- `-c` — Count characters
- `-g PATTERN` — Search for pattern
- `-a FIELD` — Extract column
- `-s OLD NEW` — Find and replace
- `-h` — Show help

## Examples

```bash
./text_tool.sh -l input.txt          # count lines
./text_tool.sh -g "error" log.txt    # search for "error"
./text_tool.sh -s old new input.txt  # replace "old" with "new"
```
