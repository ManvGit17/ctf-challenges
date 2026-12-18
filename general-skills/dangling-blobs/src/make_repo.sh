#!/bin/sh
# Builds the handout repository.
set -e
export GIT_AUTHOR_NAME=dev GIT_AUTHOR_EMAIL=dev@company.test
export GIT_COMMITTER_NAME=dev GIT_COMMITTER_EMAIL=dev@company.test
export GIT_AUTHOR_DATE="2026-06-05T10:50:00+0530" GIT_COMMITTER_DATE="2026-06-05T10:50:00+0530"

git init -q -b master "$1"
cd "$1"
echo "# Company Project" > README.md
echo "Internal notes" > notes.txt
git add README.md notes.txt
git commit -q -m "Initial commit"

for text in "temporary note" "draft document" \
    "flag{git_never_forgets}" \
    "flag{dangling_blobs_are_dangerous}" \
    "flag{d4ngl1ng_bl0bs_4re_d4nger0us}"
do
    echo "$text" | git hash-object -w --stdin >/dev/null
done
