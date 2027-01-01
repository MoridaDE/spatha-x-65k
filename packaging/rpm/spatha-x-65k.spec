Name:           spatha-x-65k
Version:        1.3.0
Release:        1%{?dist}
Summary:        Local Linux settings app for the ASUS ROG Spatha X 65K
License:        MIT
URL:            https://github.com/MoridaDE/spatha-x-65k
BuildArch:      noarch
Requires:       python3
Requires:       python3-pyqt6
Requires:       python3-evdev
Requires:       qt6-qtdeclarative
Requires:       layer-shell-qt

%description
Local HID settings, battery tray, DPI overlay, and button helpers
for the ASUS ROG Spatha X 65K on Linux with KDE Plasma.

%install
DESTDIR=%{buildroot} PREFIX=/usr %{_sourcedir}/spatha-x-65k-%{version}/packaging/install-prefix.sh

%post
if command -v udevadm >/dev/null 2>&1; then
  udevadm control --reload-rules || true
  udevadm trigger || true
fi
if command -v systemctl >/dev/null 2>&1; then
  systemctl --global enable spatha-app.service spatha-battery-tray.service \
    spatha-hotkeys.service spatha-dpi-osd.service >/dev/null 2>&1 || true
fi

%preun
if [ "$1" -eq 0 ] && command -v systemctl >/dev/null 2>&1; then
  systemctl --global disable spatha-app.service spatha-battery-tray.service \
    spatha-hotkeys.service spatha-dpi-osd.service >/dev/null 2>&1 || true
fi

%files
%license %{_datadir}/doc/spatha-x-65k/LICENSE
%doc %{_datadir}/doc/spatha-x-65k/README.md
%{_bindir}/spatha-app
%{_bindir}/spatha-battery-tray
%{_bindir}/spatha-ctl
%{_bindir}/spatha-dpi-osd
%{_bindir}/spatha-hotkeys
%{_bindir}/spatha-open
%{_datadir}/spatha-app
%{_datadir}/applications/spatha-app.desktop
%{_datadir}/applications/spatha-battery-tray.desktop
%{_datadir}/icons/hicolor/512x512/apps/spatha-app.png
%{_prefix}/lib/systemd/user/spatha-app.service
%{_prefix}/lib/systemd/user/spatha-battery-tray.service
%{_prefix}/lib/systemd/user/spatha-dpi-osd.service
%{_prefix}/lib/systemd/user/spatha-hotkeys.service
%{_prefix}/lib/udev/rules.d/72-spatha-x-65k.rules
%{_datadir}/doc/spatha-x-65k/copyright
%{_datadir}/licenses/spatha-x-65k/LICENSE
