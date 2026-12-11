#!/bin/bash

signal_handler() {
    if [ -n "$PID" ]; then
        kill "$PID" 2>/dev/null || true
        wait "$PID" 2>/dev/null || true
    fi
    exit
}

trap signal_handler SIGINT SIGTERM

snapshot() {
    find "$1" -type f -name '*.xml' -print0 |
        sort -z |
        xargs -0 -r sha256sum
}

while true; do
    if [ ! -d "$1" ]; then
        sleep 2
        continue
    fi

    ${@:2} &
    PID=$!

    previous="$(snapshot "$1")"

    while sleep 2; do
        current="$(snapshot "$1")"

        if [ "$current" != "$previous" ]; then
            kill "$PID" 2>/dev/null || true
            wait "$PID" 2>/dev/null || true
            break
        fi

        if ! kill -0 "$PID" 2>/dev/null; then
            wait "$PID" 2>/dev/null || true
            break
        fi
    done
done
