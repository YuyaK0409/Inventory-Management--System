"""Explicit selector loop for Psycopg async I/O on Windows and Linux."""

import asyncio


def new_selector_loop() -> asyncio.AbstractEventLoop:
    return asyncio.SelectorEventLoop()
