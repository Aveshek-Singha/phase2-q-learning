# What happens if rollback cannot start?

AI helped design the update procedure and tested its parts with temporary files, sample packages and a public GitHub download. I have no personal test results to report yet. The launcher and release repository are proposed designs.

The first design depended on the new application to handle rollback. In a Windows experiment, the assistant broke the new package during import. It crashed before it could read the rollback command. A separate process could still open the old version with its original settings.

That finding led to two changes. A stable launcher now handles recovery, and the trial release migrates a copy of the settings. A version number alone cannot show whether the application can read those settings. The launcher waits for a successful health check before switching.

I am least confident about a power cut during the switch. An interrupted process left the original state intact in a simulation. That test cannot show whether a storage device will preserve the latest write during a real outage.
