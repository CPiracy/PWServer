#
# Regular cron jobs for the perfect-world-locale package.
#
0 4	* * *	root	[ -x /usr/bin/perfect-world-locale_maintenance ] && /usr/bin/perfect-world-locale_maintenance
