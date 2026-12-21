# 示例 / Examples

**关注武汉的降雨，周五接孩子。** 武汉缺少匹配的本地测站资料，全球趋势无法判断接送影响。建议在出发前复查当地气象与交通公告。若希望持续检查，请先选择频率、截止时间和通知方式。

**How does Hong Kong compare with 1997?** Check the regional observations separately from
the historical Pacific series. Cite both versions. No matching local historical event means
no local comparison can be made.

After the user explicitly authorizes a one-hour terminal watch of the local service, one check per minute,
the following commands run in the skill directory. Use a separate terminal to pause, resume or cancel.
Only add `--refresh` to authorize when public network checks have also been requested.

```sh
python3 scripts/enso.py authorize --region hk --minutes 60 --every 60 --allow-checks --allow-notify
python3 scripts/enso.py run
python3 scripts/enso.py pause
python3 scripts/enso.py resume
python3 scripts/enso.py run
python3 scripts/enso.py cancel
```

The foreground process exits after pause, cancel or expiry. Resume re-enables the permission
until the original deadline. Restart run to continue. The host handles natural language. The script
does not contact a model.
