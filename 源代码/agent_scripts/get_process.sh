#!/bin/bash
ps aux | grep -v grep | grep "$1"
