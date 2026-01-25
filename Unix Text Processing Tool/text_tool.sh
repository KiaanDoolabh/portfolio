#!/bin/bash

show_help() {
    echo "Text Processing Tool - Command-Line Utility"
    echo ""
    echo "Usage: $0 [option] [filename] [pattern/replacement/field]"
    echo "Options:"
    echo "  -l            Count number of lines"
    echo "  -w            Count number of words"
    echo "  -c            Count number of characters"
    echo "  -g PATTERN    Search for pattern using grep"
    echo "  -a FIELD      Extract field/column (space-separated) using awk"
    echo "  -s OLD NEW    Substitute OLD with NEW using sed"
    echo "  -h            Show this help menu"
    echo ""
    echo "Examples:"
    echo "  $0 -l input.txt"
    echo "  $0 -g error input.txt"
    echo "  $0 -s old new input.txt"
}

if [ $# -lt 2 ]; then
    show_help
    exit 1
fi

option=$1

case "$option" in
    -l)
        wc -l < "$2"
        ;;
    -w)
        wc -w < "$2"
        ;;
    -c)
        wc -m < "$2"
        ;;
    -g)
        if [ $# -lt 3 ]; then
            echo "Error: Missing pattern or file."
            exit 1
        fi
        grep --color=always "$2" "$3"
        ;;
    -a)
        if [ $# -lt 3 ]; then
            echo "Error: Missing field number or file."
            exit 1
        fi
        awk -v field="$2" '{print $field}' "$3"
        ;;
    -s)
        if [ $# -lt 4 ]; then
            echo "Error: Missing substitution pattern."
            exit 1
        fi
        sed "s/$2/$3/g" "$4"
        ;;
    -h)
        show_help
        ;;
    *)
        echo "Invalid option. Use -h for help."
        ;;
esac
