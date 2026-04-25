#!/bin/bash
echo "=== System Info ==="
hostname
cat /etc/os-release | grep PRETTY_NAME
uname -r
uname -m
date
