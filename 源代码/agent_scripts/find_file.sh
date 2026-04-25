#!/bin/bash
find /home /var/log /tmp -name "*$1*" 2>/dev/null
