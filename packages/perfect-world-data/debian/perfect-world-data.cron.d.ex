#
# Regular cron jobs for the perfect-world-data package.
#
0 4	* * *	root	[ -x /usr/bin/perfect-world-data_maintenance ] && /usr/bin/perfect-world-data_maintenance
