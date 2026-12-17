Name:           kde-screen-corners
Version:        %{pkg_version}
Release:        1%{?dist}
Summary:        Rounded screen corners for KDE Plasma on Wayland
License:        GPL-3.0-or-later
URL:            https://github.com/SeeDborg/kde-screen-corners
Source0:        %{name}-%{version}.tar.gz
BuildArch:      noarch

Requires:       python3
Requires:       gtk3
%if 0%{?suse_version}
Requires:       python3-gobject
Requires:       python3-gobject-cairo
Requires:       python3-cairo
Requires:       typelib-1_0-Gtk-3_0
Requires:       typelib-1_0-GtkLayerShell-0_1
%else
Requires:       python3-gobject
Requires:       python3-cairo
Requires:       gtk-layer-shell
%endif

%description
Draws a small quarter-circle mask in each corner of each screen, on the
overlay layer of wlr-layer-shell, so the display looks like it has rounded
edges. Masks are click-through, follow monitor hotplug, and can be limited
to some screens. Starts automatically with the Plasma session.

%prep
%setup -q

%build

%install
install -Dm755 %{name}.py           %{buildroot}%{_bindir}/%{name}
sed -i '1s|^#!.*|#!/usr/bin/python3|' %{buildroot}%{_bindir}/%{name}
install -Dm644 %{name}.desktop      %{buildroot}%{_sysconfdir}/xdg/autostart/%{name}.desktop

%files
%license LICENSE
%doc README.md README.fr.md %{name}.conf.example
%{_bindir}/%{name}
%config(noreplace) %{_sysconfdir}/xdg/autostart/%{name}.desktop
