#!/bin/bash
sudo userdel -r "$1" && echo "用户 $1 删除成功"
