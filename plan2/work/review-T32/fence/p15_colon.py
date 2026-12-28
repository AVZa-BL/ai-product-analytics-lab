src = open("p3_pipe.py").read().split('trial("iOS 3.4: new tutorial and SDK update", label="baseline")')[0]
exec(compile(src, "p3", "exec"))
# the name by the reader: text before the first colon; the verifiers cut at the first ': '
trial("Maintenance 02:00-04:00 UTC: DB migration", label="time of day in the name (reader name)")
trial("Maintenance 02:00-04:00 UTC: DB migration", sentence_text="Maintenance 02:00-04:00 UTC precedes the onset of iOS by 4 days.", label="time of day, verifier-side name")
trial("iOS 3.4:new tutorial", label="no space after the colon (reader name)")
trial("iOS 3.4:new tutorial", sentence_text="iOS 3.4:new tutorial precedes the onset of iOS by 4 days.", label="no space, whole text as name")
trial("iOS 3.4 : new tutorial", label="space before the colon (reader name)")
