Name:           fetchflow
Version:        0.1.0
Release:        1%{?dist}
Summary:        Configuration-driven website extraction engine
License:        Unspecified
BuildArch:      x86_64

%description
FetchFlow is a command-line website extraction engine.

%prep

%build

%install
install -D -m 0755 %{_sourcedir}/fetchflow %{buildroot}%{_bindir}/fetchflow
install -d %{buildroot}%{_datadir}/fetchflow/configs
cp -a %{_sourcedir}/configs/. %{buildroot}%{_datadir}/fetchflow/configs/

%files
%{_bindir}/fetchflow
%{_datadir}/fetchflow/configs

%changelog
* Wed Dec 30 2026 FetchFlow Maintainers - 0.1.0-1
- Initial package
