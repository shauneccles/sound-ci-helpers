set report to ""
tell application "System Events"
	repeat with p in (every process whose name is "UserNotificationCenter" or name is "universalAccessAuthWarn" or name is "NotificationCenter" or name is "SecurityAgent" or name is "tccd")
		repeat with w in (every window of p)
			set report to report & "PROMPT " & (name of p) & ": "
			try
				repeat with s in (every static text of w)
					set report to report & (value of s) & " | "
				end repeat
			end try
			try
				set report to report & "buttons: " & (name of every button of w as string)
			end try
			try
				click button "Allow" of w
				set report to report & " -> clicked Allow"
			end try
			set report to report & linefeed
		end repeat
	end repeat
end tell
return report
