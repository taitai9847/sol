Claude Code では質問に AskUserQuestion、計画に TodoWrite、委譲に Agent（sol:sol-worker または読み取り役 sol:comment-reaper）、スキル呼び出しに Skill（sol:名前）を使う。未提供なら通常の会話・箇条書き・手元での逐次処理・隣の SKILL.md の読み込みで代替し、独立レビューの有無を報告する。
モデル設定は ~/.claude/rules/sol-models.md。使える model と effort のみ指定し、未指定なら環境の既定値。検証スキルの作成先は .claude/skills/。
