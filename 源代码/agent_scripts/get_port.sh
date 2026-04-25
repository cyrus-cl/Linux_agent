#!/bin/bash
ss -tulpn | grep ":$1"
