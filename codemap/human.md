# コードの地図: ③ human(人の操作)

自動で作った物(`python dev/code_map.py`)。手で直さない。目次は [index.md](index.md)。`file:line` の行の番号は作った時点の物。

## src/human/

- **__init__.py** (2 行) — ③ 人の操作。① ② の成果物とは別に人の直し(人の層・上書き)を書き、その段からやり直しを頼む。人の直しから学習データを作る。ytt と ② flow を import してよい(① pipeline は ② を通す)
- **judgments.py** (214 行) — 人の判断の記録(judgments.jsonl。MARKS-3 の S1a)。人か友人が切り抜きを判断したときだけ 1 行足す。評価と学習が読む人の判断はここだけ。
  - 名前: `friend_value` :39・`path` :48・`record` :122・`retract` :132・`rows` :163・`keys` :178・`fold` :191

## src/human/check/

- **__init__.py** (3 行) — ③ 確かめる(V1。カードの答えの記録 answerlog・答えを実物へ反映する土台 apply・文書の行を直す口 _doc と、種類ごとの反映 timerow・value・voice・section・cutcard。読み read・声ですか speech は 10-31 に消した。
- **_doc.py** (120 行) — 「確かめる」の文書の行を直す 1 つの口(読み・時刻・声のカードの反映と Z が使う。opt-human 6-1)。
  - 名前: `card_switch` :24・`busy` :38・`edit_row` :46・`edit_fields` :70・`revert_fields` :80・`doc_id` :94・`row_target` :102・`choice` :112
- **answerlog.py** (223 行) — 「確かめる」の答えの記録(資料の git:before-1028-cleanup:docs/design/v1-check-build.md の 3-1)。
  - 名前: `answers_path` :50・`old_path` :54・`new_id` :63・`day_of` :68・`card_mark` :73・`append` :83・`class State` :118・`state` :200・`read_skips` :206・`add_skip` :214
- **apply.py** (310 行) — 「確かめる」の答えを実物へ反映する土台(資料の git:before-1028-cleanup:docs/design/v1-check-build.md の 3-2・3-3)。
  - 名前: `class Context` :46・`register` :70・`flush` :209・`answer` :216・`undo` :257・`unknown` :283・`skip` :303
- **cutcard.py** (44 行) — 「確かめる」の自動カットのカードの答えの記録(CUT-CARD。決定: plan/opt-eval.md の Q4 自動カットのカード)。
  - 名前: `enabled` :25
- **section.py** (304 行) — 「確かめる」の評価のレーンの区間カードの反映(C-EVAL (2)。決定 3-47「確かめると評価をまとめる」・3-49 Q2。設計の相談は Fable)。
  - 名前: `enabled` :296
- **symbol.py** (213 行) — 「確かめる」の記号のカード「この文の、この記号は消してよいか」の反映と、記号の決まりの案(11-01 ユーザー「消してよかったかを見直す道具は確かめるに作ればよくない？」・
  - 名前: `code_of` :31・`char_of` :36・`scene_label` :47・`extra_path` :58・`rules_path` :63・`read_rules` :74・`decided_scenes` :84・`proposals` :150・`decide` :175・`unsure_list` :193・`summary` :205
- **timerow.py** (109 行) — 「確かめる」の時刻のカード「行の時刻が合っているか」の反映(資料の git:before-1028-cleanup:docs/design/v1-check-build.md の 3-2・5 節・決定 3-41)。
  - 名前: `_move` :21・`_check` :29・`_times` :50・`_apply_time` :54・`_revert_time` :86
- **value.py** (188 行) — 「確かめる」の価値のカード(切り抜く価値があるか = 70 点以上か)の反映(資料の git:before-1028-cleanup:docs/design/v1-check-build.md・決定 3-41)。
  - 名前: `_score` :36・`_code` :47・`_msg` :51・`_need` :55・`_auto_check` :65・`_cand_check` :79・`_auto_apply` :84・`_auto_revert` :96・`_studio` :108・`_set_status` :115・`_cand_apply` :144・`_cancel_export` :159・ほか 1
- **voice.py** (436 行) — 「確かめる」の誰の声のカード(voice:diar)の答えの形・選択肢・反映・声の覚え直し(資料の git:before-1028-cleanup:docs/design/v1-check-build.md の 3-2・5 節、
  - 名前: `diar_enabled` :60・`doc_embedding` :82・`registry` :87・`options_for` :102・`guess_for` :123・`buttons` :139・`people_for` :148・`answer_names` :296・`collab_docs` :314
- **voicebook.py** (295 行) — 声の登録簿を「確かめる」の答えから作り直す(11-03 情報をまとめる所の 1。ユーザー「すすめていい」「全部入れる」)。
  - 名前: `class BuildRefused` :34・`materials` :38・`learned_answers` :65・`learned_rows` :70・`learned_docs` :83・`build` :121・`lost` :197・`diff` :209・`missing_path` :220・`missing_ids` :224・`rebuild` :231・`pending` :256・ほか 2

## src/human/cut/

- **__init__.py** (2 行) — ③ カット(残す区間・たたき台)。中身は無い = カットとパックの口は human/proof/store の後半(notes:plan/done/opt-human.md の 2e-1)

## src/human/find/

- **__init__.py** (2 行) — ③ 配信の検索(YouTube Data API・事務所の登録)
- **fake_yt.py** (119 行) — ① 配信の検索 rank.py の疑似 YouTube Data API(STUDIO_FAKE=1 のときだけ使う。ネットワークなし。e2e と画面の確かめが使う)。
  - 名前: `fake_channel_id` :20・`fake_video` :24・`fake_get` :34・`fake_live` :97
- **rank.py** (640 行) — ③ 配信の検索: 事務所・所属チャンネルの登録と、YouTube Data API による検索ジョブ。
  - 名前: `yt_get` :64・`parse_ref` :74・`sanitize_registry` :100・`load_registry` :133・`parse_regions` :274・`validate_search` :323・`run_search` :449・`parse_live_agencies` :542・`live_list` :555・`get_registry` :578・`put_registry` :582・`resolve` :589・ほか 7

## src/human/friend/

- **__init__.py** (2 行) — ③ 友人: 受付(Dropbox)→ まとめて実行(②)に流す → 届ける。友人の返事・送り返し・ライブの依頼の結びつき
- **bugs.py** (709 行) — ③ 人の層: 友人の PC の不具合の書き出しを受け取って仕分けし、要対応があれば Claude Code を画面なしで 1 回起こす(10-25 ユーザーの OK。
  - 名前: `guide_for` :159・`bugs_dir` :169・`parse` :177・`triage` :190・`kind_of` :224・`context` :254・`wrap` :273・`records` :292・`scan` :302・`delivered` :370・`guard` :433・`friend_first` :450・ほか 5
- **friend_feedback.py** (99 行) — 友人の「要らない」を PC 側で片付ける(notes:docs/spec/friend.md の 2-14。ユーザー「不採用の場合こちらにフィードバック」)。
  - 名前: `record_delivery` :22・`find_delivery` :27・`apply` :63
- **intake.py** (896 行) — 友人からの依頼の受付(notes:docs/spec/friend.md)。
  - 名前: `configured_folder` :96・`out_dir_of` :107・`submit_urls` :112・`submit_file` :136・`youtube_id` :146・`parse_lines` :152・`decode_text` :178・`probe_video` :192・`youtube_info` :204・`parse_ranges` :252・`class Intake` :281
- **live_requests.py** (22 行) — 友人のライブ配信の依頼と録画の結びつき(notes:docs/spec/friend.md の 2-15)。
  - 名前: `settings_label` :19
- **notify.py** (228 行) — 友人の不具合・更新の知らせを、ツールが読んだその時にまとめ役のセッションへ届ける「知らせだけの軽い起こし」(10-25 ユーザーの決め)。
  - 名前: `collect` :75・`message` :101・`to_name` :116・`batch_send` :165・`tick` :216
- **owner.py** (115 行) — ③ 人の層: 受付のフォルダの持ち主(今の道具か、新しい道具 friend-requests か)を決める 1 か所(根っこの直しの段 8 = 横2。
  - 名前: `new_host_dir` :36・`owner` :45・`owner_is_new` :69・`taken_by_new` :74・`host_running` :81・`live_request` :86・`hand_over_live` :94
- **pubqueue.py** (166 行) — ③ 人の層: 友人の zip を配る待ちの列と、3 時間ごとの配る回(ユーザーの PC。友人の zip はまとめて配る決め・10-25 ユーザーの OK。
  - 名前: `items` :53・`hold_of` :59・`set_hold` :65・`add` :79・`take` :87・`changes` :96・`slot_of` :101・`tick` :107
- **returns.py** (504 行) — ③ 人の層: 友人からの送り返しを受け取って並べる(F1 の F2。資料の git:before-1028-cleanup:docs/design/f1-build.md の (f1d))。
  - 名前: `returns_dir` :60・`extract` :98・`parse_verdict` :132・`parse_notice` :187・`scan` :222・`recent_notices` :430・`iter_requests` :469
- **trials.py** (47 行) — 友人の PC の裏の試し(friendapp/trial)の結果を、3 日で消える 診断\ から作業データの app/friend-trials/<試しの id>.json へコピーする(12-07)。
  - 名前: `scan` :18
- **upwatch.py** (166 行) — ③ 人の層: 友人のアプリの更新の見張り(ユーザーの PC。友人のアプリの更新の決め・10-25 ユーザーの OK。notes:plan/友人の不具合の自動対応-1025.md の「更新」)。
  - 名前: `published` :54・`friend_now` :69・`last_seen` :91・`alerts` :104・`add_alert` :111・`scan` :121
- **voicein.py** (143 行) — 友人の PC から届いた声の材料の受け取り(10-24 夜。作る側 = friendapp/voicesend。案 = 資料の git:before-1028-cleanup:plan/声の材料を友人のPCから-1024.md)。
  - 名前: `class Refused` :33・`take` :59

## src/human/proof/

- **__init__.py** (2 行) — ③ 字幕の校正(文書の置き場と機械の層・人の層・カットの「カット済」・文字起こしと再認識のジョブ・別の読み・話者と声・辞書と名簿の学習・校正の記録)
- **alt.py** (416 行) — ③ 人の操作の層 human/proof: 2つ目のエンジンとの食い違いに候補を出す(精度改善の計画 第2版 D1-b。資料の git:before-1028-cleanup:plan/line-b-transcription.md)。
  - 名前: `alt_engine_key` :61・`alt_info` :70・`alt_first_run` :79・`alt_spec` :88・`alt_path` :121・`read_alt` :126・`run_alt` :136・`alt_after_transcribe` :160・`alt_notation_only` :193・`alt_diffs` :220・`alt_cached` :344・`alt_spans_of` :356・ほか 3
- **doc_jobs.py** (358 行) — ③ 人の操作の層 human/proof: 文字起こしのジョブの本体(run_job)と書く先の決め方・受付(validate_job と
  - 名前: `set_learning` :39・`glossary_of` :44・`validate_job` :61・`public_job` :130・`subtitle_settings` :168・`split_chars_for` :182・`learned_finder` :200・`dict_learned` :211・`carry_overrides` :229・`run_job` :268・`run_transcribe_job` :278・`redo_targets` :336
- **layers.py** (1056 行) — ③ 文書を「機械の層 + 人の層」から組み立てる純粋な関数(O2-1。RS8。決定 3-37 の (r8r)〜(r8u)・notes:plan/done/rs8-cases-ui.md の決めたこと 3)。
  - 名前: `match` :65・`compose_rows` :323・`compose` :419・`split_meta` :440・`diff` :546・`mach_changes` :631・`pick` :651・`assign_speakers` :687・`carry` :742・`mach_from_doc` :824・`advance_mach` :865・`replace_mach_span` :913・ほか 4
- **learn.py** (450 行) — ③ 人の操作の層 human/proof: 人が直した内容からの学習(機械の出力と人の行の対応づけ・「誤=>正」の統計・確度)と、行への修正の提案・
  - 名前: `align_groups` :28・`prep_rows` :47・`is_nosub` :62・`split_nosub` :66・`row_text` :91・`learn_events` :102・`learn_groups` :144・`load_feedback` :208・`unrecord_feedback` :238・`record_feedback` :260・`forget_doc` :282・`learn_rules` :301・ほか 6
- **machpick.py** (46 行) — ③ 3 択の口(RS8 O2-4。決定 3-37・notes:plan/done/rs8-cases-ui.md の決めたこと 3 の案 A): 機械の結果が変わって人の直しと食い違う行(印 layers.MACH_CHANGED)を
  - 名前: `changes` :15・`pick` :24
- **rerun.py** (463 行) — ③ 人の操作の層 human/proof: 再認識(選んだ行 each・範囲 range)のジョブの本体と、文書への反映・
  - 名前: `record_rerun` :49・`apply_retranscribe` :85・`replace_original_multi` :154・`thin_rows` :173・`apply_range` :186・`run_retranscribe` :231・`rebuild_whole` :277・`validate_retranscribe` :368・`validate_whole` :404・`validate_rerun` :434
- **retime.py** (32 行) — ③ 人の操作の層 human/proof: 行の時刻の候補の API の包み POST /api/retime {id, rows: [行の id…]}
  - 名前: `retime_engine` :12・`retime_doc` :18
- **speakers.py** (806 行) — ③ 人の操作の層 human/proof: 話者判別の結果を文書へ(apply_diarization・1 人指定 single_speaker・守る行 diar_keep_row)・判別のジョブの受付と文書への書き込み(validate_diarize・
  - 名前: `set_context_namer` :32・`check_context_namer` :41・`apply_diarization` :63・`diar_keep_row` :80・`validate_diarize` :171・`single_speaker` :195・`run_diarize` :223・`autodiar_enabled` :280・`autodiar_ready` :285・`autodiar_enqueue` :305・`autodiar_after_transcribe` :337・`is_generic_speaker_name` :424・ほか 9
- **store.py** (1165 行) — ③ 文書の置き場: 文書を書く唯一の口 commit と機械の層・人の層(層が正 = 文書は組み立て済みの写し・古い写しの読み直し fresh_copy)・保存の錠 saving・
  - 名前: `tx_path` :37・`write_doc` :41・`read_layers` :73・`commit` :114・`layers_for` :171・`fresh_copy` :201・`snapshot` :251・`backup_doc` :259・`sanitize_sub_style` :278・`sanitize_transcript` :291・`doc_length` :373・`good_row` :394・ほか 37
- **voiceclips.py** (215 行) — 声を覚える材料の短い音(10-24 夜。ユーザー「誰の声をメンバー全員分」・「精度に関係する物は残す」)。
  - 名前: `root` :28・`index` :40・`clip_path` :54・`media` :63・`make` :72・`put_bytes` :106・`timeline_wav` :135・`bgm` :199
- **voicerebuild.py** (163 行) — 覚えた声を 1 行ずつ外してまとめ直す(10-25 ユーザーとまとめ役が 1 行ずつ聞いて確かめた結果。資料の git:before-1028-cleanup:plan/間違った正解のリスク-1025.md の 6)。
  - 名前: `rows_path` :23・`row_vectors` :47・`backfill` :64・`rebuild` :96

## src/human/review/

- **__init__.py** (2 行) — ③ 候補の確認(手動マーク・採用と不採用・端の調整・その記録)
- **machinelog.py** (102 行) — スタジオのマークの機械の記録(machine_marks.jsonl。10-19 ③ の統合 Q2 で feedback.jsonl から名前を変えた)。
  - 名前: `path` :33・`record` :63・`nearest_auto` :81
- **store.py** (855 行) — ③ 動画とマークの保存(data.json)。スレッドセーフ・原子的に書き込む。スタジオの `Store` が書き手(スタジオなしの書き手は ② flow/studiobook の StudioBook)。
  - 名前: `offset_from_anchors` :97・`class SeriesCache` :197・`class Store` :236

## テスト

- tests/human/_workdata.py — 人の操作のテストが共有する、一時の作業データの準備(S4)。
- tests/human/test_judgments.py — 人の判断の記録(human/judgments)のテスト: 書いて読む・壊れた行・key の重複・fold の 3 レーンと retract と時刻順・.old・知らない what
- tests/human/check/test_apply.py — 「確かめる」の答えの記録(src/human/check/answerlog.py)と反映の土台(apply.py)の単体テスト。一時フォルダと偽の反映の部品だけを使う。
- tests/human/check/test_cutcard.py — 「確かめる」の自動カットのカードの答えの記録(src/human/check/cutcard.py)の単体テスト: 答えの形(出どころごとの選び)・
- tests/human/check/test_section.py — 評価のレーンの区間カードの反映(src/human/check/section.py)の単体テスト。一時の作業データに評価用の文書を作って、答える・戻すを確かめる。
- tests/human/check/test_symbol.py — 「確かめる」の記号のカードの反映(src/human/check/symbol.py)の単体テスト: 答えの形・「例外にする」で字を足し Z で外す・
- tests/human/check/test_timerow.py — 時刻のカードの反映(src/human/check/timerow.py)の単体テスト。一時の作業データに文書を作って、答える・戻すを確かめる。
- tests/human/check/test_value.py — 価値のカードの反映(src/human/check/value.py)の単体テスト。入口が渡す口(studio)は偽物。value:auto は記録だけ(案件の口を呼ばない)。
- tests/human/check/test_voice.py — 「確かめる」の誰の声のカード(src/human/check/voice.py)の単体テスト: 答えの形・選択肢と予想・文書の行への反映(commit why check:voice)と Z・
- tests/human/friend/test_bugs.py — src/human/friend/bugs.py(友人の不具合の書き出しの受け取り・仕分け・AI を起こす口)のテスト。リポジトリ直下で:
- tests/human/friend/test_friend_feedback.py — 友人の「要らない」を PC 側で片付ける(src/human/friend/friend_feedback.py)の単体テスト。ごみ箱は本物の cleanup.Cleanup(一時フォルダ)。
- tests/human/friend/test_intake.py — 友人からの依頼の受付(src/human/friend/intake.py)の単体テスト。まとめて実行・ffprobe・yt-dlp は偽物。
- tests/human/friend/test_notify.py — src/human/friend/notify.py(友人の知らせをまとめ役へ届ける軽い起こし)のテスト。リポジトリ直下で:
- tests/human/friend/test_pubqueue.py — src/human/friend/pubqueue.py(友人の zip を配る待ちの列と 3 時間ごとの配る回)のテスト。リポジトリ直下で:
- tests/human/friend/test_returns.py — src/human/friend/returns.py(友人の送り返しの受け取り。F1 の F2)のテスト。リポジトリ直下で:
- tests/human/friend/test_upwatch.py — src/human/friend/upwatch.py(友人のアプリの更新の見張り)のテスト。リポジトリ直下で:
- tests/human/proof/test_alt.py — 2つ目のエンジンとの食い違いに候補を出す機能のテスト。
- tests/human/proof/test_autodiar.py — 評価用の文書の文字起こしのあとの話者の自動判別(human/proof/speakers の autodiar_*・eval/drill/evalbatch の後追い)のテスト。
- tests/human/proof/test_commit.py — 文書を書く唯一の口 human/proof/store.commit のテスト(動きは write_doc と同じ・why をログに残す)。
- tests/human/proof/test_doc_jobs.py — human/proof/doc_jobs のテスト(serve なしで読める・人の行の引き継ぎ)。
- tests/human/proof/test_doc_placement.py — 文書の置き場所(ytt/docloc の索引)を人の側の部品が使うことのテスト。
- tests/human/proof/test_layers.py — 文書を「機械の層 + 人の層」から組み立てる関数(human/proof/layers)のテスト。
- tests/human/proof/test_machpick.py — 3 択の口(human/proof/machpick と layers.mach_changes・pick)のテスト。
- tests/human/proof/test_opt_h1_fixes.py — ③ 校正の小物(名前の比べ方・学習の統計・名簿・覚え直しの行・再認識の単語)のテスト。serve なしで読める。
- tests/human/proof/test_primary_ops.py — 層が正(機械の層 + 人の層)のときの機械の操作のテスト。
- tests/human/proof/test_proof_api.py — 校正まわりの API の確かめ(編集の画面の裏の API だけで確かめる)。
- tests/human/proof/test_retime.py — 行の時刻を単語の時刻に合わせる候補(T1 の簡易版)のテスト(計算は pipeline/transcribe/retime.py・文書を読む包みは human/proof/retime.py)。
- tests/human/proof/test_smooth.py — 話者の細切れをならす(smooth_labels・smooth_speakers・apply_diarization(smooth)・設定 diarSmooth)のテスト。
- tests/human/proof/test_voiceclips.py — 誰の声のカードの行の短い音(src/human/proof/voiceclips.py。10-24 夜): 元の動画から行の前後 1 秒を 16kHz の wav に切り出し、
- tests/human/proof/test_voicerebuild.py — 覚えた声を 1 行ずつ外してまとめ直す(src/human/proof/voicerebuild.py。10-25)。声の特徴は偽物(本物のモデルは使わない)。
- tests/human/proof/test_voices.py — 話者の声を覚える(A-3)のサーバー側のテスト。
- tests/human/review/test_studio.py — human/review/store.py の単体テスト(ネットワーク・ffmpeg 不要)。 実行(リポジトリ直下): py -3.12 -m unittest tests/human/review/test_studio.py
