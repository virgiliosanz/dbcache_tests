# About

This project tests the dbcache cache-aside proxy.
Thre are 2 main tests here:

## Dependencies

Install uv from https://github.com/astral-sh/uv

## Load test

Run it using: uv run run.py -i -d <minutes> <database>

- -i cleans and populates the database
- -d <minutes> number of minutes to load testing the proxy
- <database> Now only supports pgsql

## Consistency test

It checks if the proxy doesnt break anything, while checking expected results:

  $ uv run consistencia.py 

