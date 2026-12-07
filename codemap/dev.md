# コードの地図: dev・setup(開発の道具)

自動で作った物(`python dev/code_map.py`)。手で直さない。目次は [index.md](index.md)。`file:line` の行の番号は作った時点の物。

## dev/

- **_common.py** (48 行) — dev/ の道具が共通で使う小物(標準ライブラリだけ)。guard_hook.py・push_helper.py は単独で動く条件なので、ここを読まない。
  - 名前: `console_utf8` :9・`find_node` :18・`read_utf8` :31・`write_utf8` :37・`tracked_files` :43
- **build_friend_zip.py** (964 行) — 友人の PC に配る zip(新しいアプリ FriendApp + ② + ① の Python のコード + 埋め込み用 Python + 部品)を作る道具(設計 資料の git:before-1028-cleanup:docs/design/f1-build.md の 2・3 節)。
  - 名前: `class BuildError` :131・`say` :135・`download` :147・`cached` :159・`wheel_pins` :194・`pip_download` :212・`wheels` :222・`check_certifi` :259・`unzip_into` :275・`lay_python` :300・`src_files` :325・`lay_src` :340・ほか 28
- **code_map.py** (466 行) — コードの地図と言葉の索引を作る道具(AI のセッションがコードの場所を早く見つけるため)。
  - 名前: `git_files` :53・`skipped` :57・`is_test` :61・`read` :65・`one_line` :73・`comment_head` :85・`py_info` :112・`js_info` :143・`cs_info` :164・`info` :186・`layer_of` :199・`norm_route` :206・ほか 12
  - 受ける口: 
- **demo_env.py** (360 行) — 見本のデータで入口と3ツールを動かす(画面の見直し・画面の写真・手での確認用)。本物の作業データには触らない。
  - 名前: `run` :48・`make_media` :52・`seed` :66・`seed_check` :191・`seed_requests` :261・`main` :302
- **dev_stats.py** (90 行) — 開発の無駄の見張り(10-25 まとめ役): 日ごとの入口の起動し直しの回数と、コミットのうち作業のコミットの割合を数える(読むだけ)。
  - 名前: `restarts` :28・`commits` :47・`table` :60・`main` :73
- **doc_state.py** (237 行) — 計画の資料の頭の `状態`・`線` を計画の正(保管庫の plan/data/)から決めて書く・食い違いを止める。
  - 名前: `plan_data` :28・`task_lines` :34・`decide` :43・`derived` :51・`front` :75・`read_props` :86・`write_props` :110・`write` :143・`plan_docs` :152・`check` :162・`sync` :199・`main` :217
- **drift_report.py** (182 行) — 資料どうし・資料とコードの食い違いをまとめて流し、件数と中身を画面に出す(書くファイルは無い)。
  - 名前: `read` :32・`md_files` :37・`is_index` :46・`caps` :55・`entry_docs` :71・`sentences` :78・`duplicates` :98・`collect` :110・`render` :119・`cell` :140・`write_report` :145・`main` :162
- **dropbox_auth.py** (165 行) — 友人のアプリの Dropbox の鍵を作る(ユーザーの PC で1回だけ。標準ライブラリと ytt の fsio だけ)。
  - 名前: `make_verifier` :40・`challenge_for` :47・`authorize_url` :53・`token_request_body` :65・`exchange` :74・`extra_scopes` :95・`missing_scopes` :101・`write_config` :109・`main` :114
- **fetch_webview2.py** (75 行) — 友人のアプリ FriendApp.exe が使う WebView2 の部品(DLL 3 つ)を NuGet の公式パッケージから取る(F3-1。notes:plan/done/f1-friend-requirements.md の C-1-1)。
  - 名前: `have` :29・`extract` :38・`main` :54
- **friend_bugs.py** (62 行) — 友人の不具合の書き出しの一覧を見る・友人の PC に「送って」の印を置く(ユーザーの PC。notes:plan/友人の不具合の自動対応-1025.md)。
  - 名前: `main` :28
- **friend_demo.py** (332 行) — 友人の受信箱(src/friendapp)を見本のデータで動かす(画面の見直し・ui_audit・手での確認用)。本物の作業データ・② には触らない。
  - 名前: `demo_fetch` :33・`demo_probe` :38・`class StubQueue` :43・`class StubEngine` :68・`demo_thumb` :95・`class DemoStreams` :104・`seed` :146・`write_demo_fetch` :219・`class DemoDownloader` :233・`demo_file` :246・`write_demo_update` :256・`main` :268
- **friend_diag.py** (251 行) — 友人のアプリから届いた診断の記録を読む(ユーザーの PC。notes:docs/spec/friend.md の 13-11)。AI が原因を調べるときに流す。
  - 名前: `default_dir` :36・`prune` :47・`load` :61・`is_error` :84・`live_lines` :95・`lines_of` :145・`main` :208
- **friend_preflight.py** (1257 行) — 友人に配る zip を、配る前にこの PC で「友人の PC と同じ状態」にして通しで試す(配る前の検査。notes:docs/spec/friend.md の 13-11)。
  - 名前: `class Preflight` :84・`class Report` :88・`free_port` :114・`link_or_copy` :120・`unpack` :129・`break_fetch` :148・`place_models` :158・`mirror_map` :182・`lay_shim` :198・`friend_env` :209・`fake_media` :239・`check_imports` :246・ほか 38
- **friend_preflight_shim.py** (287 行) — 配る前の検査(dev/friend_preflight.py)の通信の差し替え。検査が、展開した写しの python/Lib/site-packages/sitecustomize.py として置く
  - 名前: `install` :262
- **friend_trial.py** (158 行) — 友人の PC で次のアプリの部品を裏で試す束を、署名して置く・取り下げる・結果を読む(ユーザーの PC。係は src/friendapp/trial.py)。
  - 名前: `default_out` :33・`inspect` :40・`publish` :71・`withdraw` :91・`lines_of` :102・`results` :119・`main` :127
- **friend_worktime.py** (176 行) — 友人の作業の時刻の集計(新機能 D・10-23。資料の git:before-1028-cleanup:plan/人の作業なしの候補-1023.md の D)。ユーザーの PC で流す。作業データは読むだけ。
  - 名前: `data_root` :33・`verdicts` :45・`delivered` :62・`streamers` :82・`shorts` :97・`collect` :112・`main` :150
- **guard_hook.py** (431 行) — Claude Code の PreToolUse のフック: 事故のもとになる操作を機械が断る。標準ライブラリだけ・速く。
  - 名前: `class Tok` :50・`tok` :55・`tokenize` :61・`pipelines` :136・`word_of` :154・`norm_path` :170・`is_main_checkout` :183・`generated_kind` :197・`check_kill` :213・`check_sed` :239・`git_sub` :252・`check_git` :268・ほか 9
- **inbox_hook.py** (74 行) — 受け箱のフック(PostToolUse。11-07): 道具を 1 回使うたびに、自分のセッションの受け箱(dev/inbox_send.py が書く)に新しい指示があれば、
  - 名前: `take` :18・`render` :46・`main` :58
- **inbox_send.py** (75 行) — 作業中のセッションへの追加の指示を、そのセッションの受け箱に書き足す(11-07。ユーザー OK「これでいい」)。
  - 名前: `box` :28・`send` :32・`main` :49
- **land.py** (378 行) — 作業のブランチを main に入れ、版(src/ytt/version.py の VERSION と README.txt の見出し)を道具が 1 つ上げる。
  - 名前: `class Stop` :50・`git` :54・`main_worktree` :63・`bump` :74・`read_version` :79・`set_version` :86・`set_readme` :90・`needs_bump` :100・`pid_alive` :105・`class Lock` :123・`pending_paths` :170・`daily_codemap` :178・ほか 5
- **land_gate.py** (402 行) — main に入れる前の関所(dev/land.py が版を上げる前に流す)。単独でも流せる:
  - 名前: `layer_of_dir` :70・`dependents` :77・`select` :82・`pick_units` :103・`pick_by_imports` :110・`run_units` :120・`cache_path` :132・`load_cache` :137・`save_cache` :148・`count_of` :164・`run_check` :170・`run_tool` :184・ほか 12
- **layer_map.py** (130 行) — 役割の層と、今のファイルの行き先(役割で組み直す計画 `notes:plan/done/role-restructure.md` の 7 節を機械で読める形にしたもの)。
  - 名前: `layer_of` :110・`allowed` :120
- **lint.py** (396 行) — コードの見直しの合格の基準を測る道具(読むだけ。基準は `notes:docs/spec/code.md`)。
  - 名前: `walk` :64・`read` :72・`rel` :80・`is_test` :84・`class Corpus` :88・`py_files` :109・`has_mark` :116・`unused_imports` :121・`dead_names` :145・`long_functions` :160・`dup_helpers` :171・`js_dead` :187・ほか 7
- **loc.py** (356 行) — コードの行数を数える共通の道具(ユーザーと決めた数え方。セッションごとの数の食い違いを無くす)。
  - 名前: `classify` :40・`test_layer` :65・`count_text` :78・`py_docstring_starts` :92・`py_code_lines` :103・`scan_code_lines` :118・`skip_to` :172・`skip_string` :177・`prefix_code_lines` :200・`git` :228・`files_at` :235・`tally` :258・ほか 5
- **make_member_index.py** (89 行) — 確かめるの話者カードの「ほかのメンバーを足す」の欄が使う、メンバーの探し方の表を作る(11-02 ユーザー「ひらがな・ローマ字・呼び名で絞れる」)。
  - 名前: `table` :50・`main` :64
- **members_channels.py** (151 行) — 名簿 friend-apps/holo-colors/members.json の JP・DEV_IS の各メンバーに YouTube のチャンネル ID(channel)を入れる・確かめる道具。
  - 名前: `read_text` :29・`targets` :34・`norm` :43・`fetch_rss` :48・`verdict` :69・`cmd_check` :81・`cmd_set` :106・`main` :140
- **notes_tool.py** (570 行) — 資料のフォルダ(Obsidian の保管庫の中。layout.notes_root())のパスの検査と、資料を動かす道具。
  - 名前: `vault` :55・`archive_root` :59・`in_archive` :63・`missing` :69・`plan_data` :74・`data_files` :80・`rebuild_data` :97・`md_files` :105・`code_files` :113・`local_target` :121・`pseudo_link` :133・`unlink_prose` :148・ほか 11
- **plan_artifact.py** (480 行) — 資料の保管庫(layout.notes_root())の plan/ の HTML(index.html・user-tasks.html)を、claude.ai の Artifact(リンクで開けるページ。スマホでも見る)用に 1 枚ずつまとめる。
  - 名前: `read` :44・`inline_assets` :49・`main_fragment` :62・`link_paths` :71・`task_line` :86・`class Linker` :91・`line_page_name` :121・`line_groups` :125・`build_line_page` :140・`build_line_pages` :160・`build_index` :167・`first_sentences` :205・ほか 12
- **plan_data.py** (308 行) — 計画のデータ(保管庫の plan/data/。計画の正)を 1 件 1 ファイルで持ち、表示用の plan/data.js を集めて作る。
  - 名前: `plan_dir_default` :41・`data_dir` :45・`has_split` :49・`read_text` :55・`write_atomic` :60・`ordered_keys` :69・`dumps` :74・`slug` :78・`file_name` :97・`items` :101・`sort_key` :117・`main_version` :121・ほか 7
- **push_helper.py** (263 行) — push.bat の補助。標準ライブラリだけ。リポジトリ直下で git が使えることが前提。
  - 名前: `git` :61・`read_removals` :70・`tracked` :90・`apply_removals` :95・`staged_files` :115・`staged_blob` :121・`problems_for` :125・`check` :160・`notes_root` :179・`push_notes` :186・`main` :232
- **rule_checks.py** (474 行) — 規則(書き方・置き場所・ファイルの形)の見張り。test-trim の規則の担当。
  - 名前: `rule` :27・`read_text` :34・`read_bytes` :39・`rel` :44・`repo_files` :48・`src_py_files` :57・`non_ascii_lines` :67・`bat_problems` :72・`requirements_problems` :83・`rule_bat_ascii_crlf` :97・`rule_requirements_ascii` :108・`push_bat_problems` :117・ほか 22
- **rule_imports.py** (722 行) — 規則の見張りのうち、ソースを import して突き合わせる物(`dev/rule_checks.py` の続き)。
  - 名前: `check` :37・`c_adopt_defaults` :86・`c_live_tx_constants` :99・`c_port_ranges` :127・`c_tool_module_names` :134・`schema_shape_problems` :155・`schema_items` :210・`c_settings_schema` :225・`c_studio_schema` :250・`c_portal_title` :267・`c_static_table` :274・`c_spec_consistency` :282・ほか 21
- **run_e2e.py** (132 行) — 画面テスト(e2e)の一式を 1 本ずつ流して、1 本 1 行(所要秒・OK/FAIL の数)で出す。一式の正はこのファイルの SUITE。
  - 名前: `label` :57・`summary` :62・`selected` :69・`run_one` :82・`main` :96
- **run_unit.py** (204 行) — unittest を層ごと・フォルダごとに流す道具(1 本ずつ別のプロセス)。リポジトリ直下で:
  - 名前: `find_files` :49・`matches` :61・`build_units` :77・`run_one` :92・`report` :128・`run_all` :143・`print_summary` :162・`main` :174
- **session_start.py** (535 行) — セッションの入口の要約。新しい AI のセッションが最初に流し、今の状態を 1 画面(150 行以内)で見る。
  - 名前: `cut` :65・`run` :70・`git` :80・`read` :84・`git_block` :94・`versions` :114・`worklog_block` :123・`boundary_dirs` :139・`boundary_notes` :147・`boundary_block` :166・`todo_block` :180・`count_files` :198・ほか 18
- **signing_key.py** (97 行) — 友人のアプリの更新の署名の鍵(安全面の直し 1・10-29。手順は保管庫 今の道具の仕様/友人まわり.md の「更新の署名の鍵」)。
  - 名前: `load` :25・`new` :48・`check` :69・`main` :78
- **spec_check.py** (222 行) — 仕様(保管庫の 今の道具の仕様/。残っていれば docs/spec/ も)とコードの食い違いを探す。
  - 名前: `git_files` :47・`read` :51・`class Code` :59・`spec_files` :77・`live_lines` :86・`norm_api` :103・`clean_path` :111・`setting_keys` :116・`check` :132・`gone` :183・`main` :200
  - 受ける口: 
- **ui_audit.py** (1052 行) — 画面(UI)の見直しの合格の基準のうち、機械で測れるものを測る道具(読むだけ。基準は `notes:docs/spec/ui.md` の A)。
  - 名前: `class Findings` :107・`read` :123・`rel` :131・`screen_files` :135・`allowed` :144・`each_line` :149・`regex_starts` :157・`scan_string` :167・`scan_code` :181・`strip_js_comments` :231・`html_texts` :238・`py_strings` :253・ほか 31
  - 受ける口: `/api/info` :100
- **unknown_voices.py** (35 行) — 誰の声のカード(ソロの 10 秒・コラボの 10 秒)で [分からない] にしたカードの一覧を出す(11-02 ユーザー「わからないにしたやつ記憶しておいてほしい」)。
  - 名前: `main` :15
- **voice_rebuild.py** (59 行) — 覚えた声を 1 行ずつ外してまとめ直す道具(human/proof/voicerebuild。10-25)。本物の作業データの登録簿を書き換える(前の版は .bak-<時刻> に写す)。
  - 名前: `main` :17
- **voice_registry_rebuild.py** (61 行) — 声の登録簿を「確かめる」の答えから作り直す道具(11-03 情報をまとめる所の 1。本体は src/human/check/voicebook.py)。
  - 名前: `main` :27
- **worklog.py** (364 行) — 作業の記録(保管庫の docs/worklog/)をセッションごとのファイルに分けて書き、週のまとめを集めて作る。
  - 名前: `worklog_dir` :54・`monday` :58・`week_name` :62・`read` :66・`write` :71・`front_matter` :76・`session_entry` :89・`sessions` :99・`auto_block` :106・`merge_week` :119・`update_index` :133・`build` :148・ほか 12

## dev/obsidian/graph-history-toggle/

- **main.js** (103 行) — Obsidian のプラグイン: グラフを「いつもの見え方」と「すべてのファイル」でボタン 1 つで切り替える。
  - 名前: `migrate` :16

## setup/

- **build_whisper_vulkan.py** (167 行) — whisper.cpp を AMD などの GPU(Vulkan)用に、この PC で作る(精度改善の計画 段2-2。build-whisper-vulkan.bat から呼ぶ)。
  - 名前: `say` :33・`fail` :37・`run` :43・`find_cmake` :50・`find_vulkan_sdk` :67・`rmtree_all` :77・`sha256` :90・`main` :98
- **place_speechcpp.py** (86 行) — speech.cpp(Haas-ja の主の文字起こしの実行ファイル)を作業データに置く(11-01・保管庫 plan/Haas に替える時の変更の一覧.md の段 1)。
  - 名前: `say` :30・`fail` :34・`sha256` :40・`main` :48

## テスト

- dev/test_deps.py — 単体テストを、変えたファイルとの import のつながりから選ぶ(dev/land_gate.py の関所が使う。人の作業なしの候補 5・10-23)。
- tests/dev/plan_fixture.py — 計画のデータ plan/data/ をテストの一時フォルダに置く道具(tests/dev/test_plan_data.py・test_plan_artifact.py が使う)。
- tests/dev/test_build_friend_zip.py — dev/build_friend_zip.py(友人の PC に配る zip を作る。F1 の F4a)のテスト。ネットは使わない(偽のキャッシュ・取る関数は差し替えて呼ばれたら落とす)。
- tests/dev/test_code_map.py — dev/code_map.py(コードの地図と言葉の索引を作る道具)の古さの判定と書き出しのテスト。リポジトリ直下で:
- tests/dev/test_doc_state.py — 資料の食い違いの検査(dev/doc_state.py・dev/spec_check.py の --gone)のテスト。一時フォルダの偽の保管庫だけを使う
- tests/dev/test_drift_report.py — dev/drift_report.py の索引の判定。リポジトリ直下で:
- tests/dev/test_dropbox_auth.py — dev/dropbox_auth.py(切り抜き依頼の鍵を作る)のテスト。通信はしない(urlopen を差し替える)。
- tests/dev/test_friend_diag.py — dev/friend_diag.py(届いた診断を読む道具)のテスト。一時フォルダだけ(本物の Dropbox は読まない)。
- tests/dev/test_friend_preflight.py — 配る前の検査(dev/friend_preflight.py・dev/friend_preflight_shim.py)と、build_friend_zip.py --publish の関所のテスト。
- tests/dev/test_friend_worktime.py — dev/friend_worktime.py(友人の作業の時刻の集計。新機能 D)のテスト。一時フォルダの作業データだけを読む
- tests/dev/test_guard_hook.py — dev/guard_hook.py(PreToolUse のフックの守り)のテスト。よくある命令を並べて、通す / 断るを確かめる。一時フォルダだけを使う
- tests/dev/test_inbox.py — dev/inbox_send.py と dev/inbox_hook.py(作業中のセッションの受け箱。11-07)。一時フォルダだけ
- tests/dev/test_land.py — dev/land.py(main に入れる・版を道具が上げる)のテスト。一時フォルダの git リポジトリと worktree だけを使う
- tests/dev/test_land_gate.py — dev/land_gate.py(main に入れる前の関所)と dev/worklog.py check(報告の型)のテスト。一時フォルダだけを使う(テストは流さない)
- tests/dev/test_layering.py — 役割の層の import の向きを守るテスト(役割で組み直す計画 `notes:plan/done/role-restructure.md` の 4 節 1。RS0)。
- tests/dev/test_lint.py — dev/lint.py(コードの基準を測る道具)の部品のテスト。リポジトリ直下で:
- tests/dev/test_loc.py — dev/loc.py(コードの行数を数える道具)のテスト。小さな見本の文字列で、Python のコメント・空行・docstring の数え方と正味の差を確かめる
- tests/dev/test_no_src_workdata.py — YTT_DATA_DIR=inplace のとき、作業データ(ログ・起動中の印・書き出し先)が src の中にできないことを見張る。リポジトリ直下で:
- tests/dev/test_notes_tool.py — dev/notes_tool.py(資料のフォルダのパスの検査と、資料を動かす道具)のテスト。一時フォルダの資料のフォルダと git で確かめる
- tests/dev/test_plan_artifact.py — dev/plan_artifact.py(計画のページ plan/ を 1 枚の公開用 HTML に組む道具)のテスト。目次と Artifact 用の 1 枚・ホームの自動の部分・版と参照・図を見る。
- tests/dev/test_plan_data.py — dev/plan_data.py(計画のデータ plan/data/ の 1 件 1 ファイルと data.js の生成)のテスト。一時フォルダだけを使う
- tests/dev/test_push_helper.py — dev/push_helper.py(push.bat の補助: ファイルの削除・コミット前の検査)のテスト。一時フォルダの git リポジトリだけを使う。
- tests/dev/test_resolve_pack_contract.py — Resolve パックの契約テスト(文字起こしの文書から cut2resolve の Text+ パックを作る経路。作るのは pack.py だけ。
- tests/dev/test_rule_checks.py — 規則の見張り(dev/rule_checks.py・dev/rule_imports.py・dev/ui_audit.py の A-16〜A-19・A-37)が、破った見本で止まり、正しい見本で通ることを確かめる。
- tests/dev/test_run_e2e.py — dev/run_e2e.py(e2e の一式)の一覧が、リポジトリの e2e_*.py と食い違っていないかを確かめる。
- tests/dev/test_run_unit.py — dev/run_unit.py(層ごとに unittest を流す道具)の一覧の作り方と、1 本だけの実行。リポジトリ直下で:
- tests/dev/test_session_start.py — dev/session_start.py(セッションの入口の要約・子への指示文の下書き)のテスト。一時フォルダの git と偽の保管庫だけを使う
- tests/dev/test_worklog.py — dev/worklog.py(作業の記録のセッションごとのファイルと週のまとめ)のテスト。一時フォルダだけを使う
