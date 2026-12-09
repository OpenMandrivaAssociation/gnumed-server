Name:		gnumed-server
Version:	22.35
Release:	1
Summary:	The GNUmed back end server
Group:		System/Servers
License:	GPLv2+
URL:		https://www.gnumed.de
Source0:	https://www.gnumed.de/downloads/server/v22/%{name}.%{version}.tgz

BuildArch:	noarch

Requires:	python
Requires:	python%{pyver}dist(psycopg2)
Requires:	bzip2
Requires:	postgresql
Requires:	postgresql-plpgsql
Requires:	rsync

%description
The GNUmed project builds an open source Electronic Medical Record.
It is developed by a handful of medical doctors and programmers from
all over the world. It can be useful to anyone documenting the health
of patients, including but not limited to doctors, physical therapists,
occupational therapists.

22.35 is the current server release. The package carries the schema
and the bootstrap, upgrade, and backup tools. Database configuration
is read from /etc/gnumed.

%prep
%setup -q -n gnumed-server.%{version}

sed -i 's|^GM_SERVER_DIR=.*|GM_SERVER_DIR="%{_datadir}/gnumed/server/bootstrap"|' \
	server/gm-bootstrap_server server/gm-upgrade_server server/gm-fixup_server
sed -i '1s|#!/usr/bin/env python3|#!/usr/bin/python|' server/gm-fingerprint_db.py
sed -i '1s|#!/usr/bin/python3|#!/usr/bin/python|' server/bootstrap/bootstrap_gm_db_system.py

%build

%install
# The upstream unit names /usr/sbin. The package installs the script in the bindir.
sed -i 's|^ExecStart=.*|ExecStart=%{_bindir}/gm-backup_and_zip_database|' \
	server/gm-backup_and_zip_database.service

pushd server
for conffile in bootstrap/*.conf; do
	sed -i 's/^\(interactive[[:space:]]*=[[:space:]]*\)yes/\1no/' "$conffile"
	sed -i 's/^\(password[[:space:]]*=[[:space:]]*\)/\1 gm-dbo/' "$conffile"
done

install -d %{buildroot}%{_datadir}/gnumed/server
cp -a bootstrap pycommon sql %{buildroot}%{_datadir}/gnumed/server
install -m 644 __init__.py %{buildroot}%{_datadir}/gnumed/server
echo "%{version}" > %{buildroot}%{_datadir}/gnumed/server/version.txt

install -d %{buildroot}%{_sysconfdir}/gnumed
if [ -f etc/gnumed/gnumed-backup.conf.example ]; then
	install -m 644 etc/gnumed/gnumed-backup.conf.example \
		%{buildroot}%{_sysconfdir}/gnumed/gnumed-backup.conf
fi
install -m 644 etc/gnumed/*.conf %{buildroot}%{_sysconfdir}/gnumed/

install -d %{buildroot}%{_mandir}/man1
install -d %{buildroot}%{_mandir}/man8
install -m 644 doc/*.1 %{buildroot}%{_mandir}/man1
install -m 644 doc/*.8 %{buildroot}%{_mandir}/man8

install -d %{buildroot}%{_bindir}
for f in gm-*.sh; do
	install -m 755 "$f" %{buildroot}%{_bindir}/${f%.sh}
done
for f in gm-*.py; do
	install -m 755 "$f" %{buildroot}%{_bindir}/${f%.py}
done
for f in gm-*; do
	case $f in
	*.sh|*.py|*.service|*.timer) continue ;;
	esac
	install -m 755 "$f" %{buildroot}%{_bindir}/$f
done

install -D -m 644 gm-backup_and_zip_database.service \
	%{buildroot}%{_unitdir}/gm-backup_and_zip_database.service
install -D -m 644 gm-backup_and_zip_database.timer \
	%{buildroot}%{_unitdir}/gm-backup_and_zip_database.timer
popd

%files
%doc server/doc/README server/doc/schema/* server/GnuPublicLicense.txt
%{_datadir}/gnumed/server/
%{_bindir}/gm-*
%{_mandir}/man1/*
%{_mandir}/man8/*
%{_unitdir}/gm-backup_and_zip_database.service
%{_unitdir}/gm-backup_and_zip_database.timer
%dir %{_sysconfdir}/gnumed
%config(noreplace) %{_sysconfdir}/gnumed/*.conf

%changelog
* Mon May 21 2012 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.14-1
+ Revision: 799755
- update to 16.4

* Thu Apr 19 2012 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.13-1
+ Revision: 792126
- update to 16.3

* Sat Feb 11 2012 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.12-1
+ Revision: 772851
- update to 16.12

* Sat Dec 17 2011 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.7-1
+ Revision: 743194
- new tarball
- update to 16.7

* Fri Dec 02 2011 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.6-1
+ Revision: 737151
- Version 16.6

* Thu Dec 01 2011 Dmitry Mikhirev <dmikhirev@mandriva.org> 16.5-1
+ Revision: 736010
- imported package gnumed-server
