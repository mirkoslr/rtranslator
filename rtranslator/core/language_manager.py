"""Manage Argos Translate language packages.
List installed and available packages, download language models,
and handle their installation, uninstallation, and import.
"""
import urllib.request
from pathlib import Path

import argostranslate.package
from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    DownloadColumn,
    TransferSpeedColumn,
    TimeRemainingColumn,
)


class LanguageManager:
    def list_installed(self):
        packages = argostranslate.package.get_installed_packages()

        return [
            {
                "from_code": package.from_code,
                "from_name": package.from_name,
                "to_code": package.to_code,
                "to_name": package.to_name,
                "version": package.package_version,
            }
            for package in packages
        ]

    def list_available(self):
        argostranslate.package.update_package_index()
        packages = argostranslate.package.get_available_packages()

        return [
            {
                "from_code": package.from_code,
                "from_name": package.from_name,
                "to_code": package.to_code,
                "to_name": package.to_name,
                "version": package.package_version,
            }
            for package in packages
        ]

    def install(self, from_code: str, to_code: str):
        installed_packages = argostranslate.package.get_installed_packages()

        for installed in installed_packages:
            if (
                installed.from_code == from_code
                and installed.to_code == to_code
            ):
                raise ValueError(
                    f"Package {from_code} -> {to_code} is already installed"
                )

        download_path = self.download(from_code, to_code)

        argostranslate.package.install_from_path(str(download_path))


    def uninstall(self, from_code: str, to_code: str):
        packages = argostranslate.package.get_installed_packages()

        package = next(
            (
                package for package in packages
                if package.from_code == from_code
                and package.to_code == to_code
            ),
            None,
        )

        if package is None:
            raise ValueError(
                f"Package {from_code} -> {to_code} is not installed"
            )

        argostranslate.package.uninstall(package)

    def import_package(self, file_path: str):
        package_path = Path(file_path)

        # Use downloads directory when only filename is provided
        if package_path.parent == Path("."):
            package_path = Path("downloads") / package_path

        if not package_path.exists():
            raise FileNotFoundError(
                f"Package file not found: {package_path}"
            )

        if not package_path.is_file():
            raise ValueError(
                f"Not a file: {package_path}"
            )

        if package_path.suffix != ".argosmodel":
            raise ValueError(
                "Invalid package format. Expected a .argosmodel file"
            )

        argostranslate.package.install_from_path(str(package_path))

    def _download_from_url(
        self,
        url,
        temporary_file,
        destination,
        progress,
        task,
    ):
        """Download a package from one URL and save it to its destination."""

        request = urllib.request.Request(
            url,
            headers={"User-Agent": "rTranslator"},
        )

        with urllib.request.urlopen(request, timeout=30) as response:
            content_length = response.headers.get("Content-Length")
            total = int(content_length) if content_length else None

            progress.update(task, total=total)

            with temporary_file.open("wb") as file:
                while True:
                    chunk = response.read(64 * 1024)

                    if not chunk:
                        break

                    file.write(chunk)
                    progress.update(
                        task,
                        advance=len(chunk),
                    )

        temporary_file.replace(destination)

    def download(self, from_code: str, to_code: str):
        # Update package catalog
        argostranslate.package.update_package_index()

        # Find requested package
        packages = argostranslate.package.get_available_packages()

        package = next(
            (
                p for p in packages
                if p.from_code == from_code
                and p.to_code == to_code
            ),
            None,
        )

        if package is None:
            raise ValueError(
                f"Package {from_code} -> {to_code} is not available"
            )

        # Create download directory
        download_dir = Path("downloads")
        download_dir.mkdir(parents=True, exist_ok=True)

        destination = download_dir / f"{from_code}_{to_code}.argosmodel"
        temporary_file = destination.with_suffix(".argosmodel.part")

        errors = []

        # Download with progress bar
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            DownloadColumn(),
            TransferSpeedColumn(),
            TimeRemainingColumn(),
        ) as progress:
            task = progress.add_task(
                f"Downloading {from_code} -> {to_code}",
                total=None,
            )

            for url in package.links:
                try:
                    self._download_from_url(
                        url,
                        temporary_file,
                        destination,
                        progress,
                        task,
                    )
                    return destination

                except Exception as error:
                    errors.append(str(error))
                    temporary_file.unlink(missing_ok=True)
                    progress.reset(task, total=None)

        raise RuntimeError(
            f"Download failed: {'; '.join(errors)}"
        )
