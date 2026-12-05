<p align="center">
  <img src="docs/images/icon.png" alt="rTranslator logo" width="160">
</p>

# rTranslator

**Decentralized Translation Server for Reticulum**

rTranslator is a local, offline translation server for the [Reticulum Network Stack (RNS)](https://reticulum.network/).

It uses [Argos Translate](https://github.com/argosopentech/argos-translate), an open-source neural machine translation (NMT) framework, to provide translation services without relying on cloud platforms or external translation APIs.

A node running rTranslator can perform translations locally and expose its translation service over Reticulum, allowing other authorized nodes to submit text and receive translations through an encrypted RNS Link.

The goal is to make language translation available as a decentralized network service, accessible even through networks that do not rely on the conventional Internet.

## Screenshots

### Command-line help

The available commands and options:

![rTranslator command-line help](docs/images/help.png)

### Downloading a language package

Download progress for an English-to-French language package:

![Downloading a language package](docs/images/download.png)

### Local translation

Example of a translated text displayed by the CLI:

![Local translation output](docs/images/translated-text.png)

### Remote translation over Reticulum

A client sends a translation request to a remote rTranslator node:

![Remote translation over Reticulum](docs/images/rns-translation.png)

### Translation server

Starting the server and waiting for incoming Reticulum connections:

![rTranslator server listening](docs/images/listen.png)

### Importing a language package

Importing a downloaded Argos Translate language package:

![Importing a language package](docs/images/import.png)

## Features

- Local neural machine translation with Argos Translate.
- Remote translation over Reticulum.
- Communication between client and server using an RNS Link.
- Identity-based access control for the translation service.
- Language package management through the command-line interface.
- Offline translation without external translation APIs.
- Support for translation through intermediate languages when a direct language pair is unavailable.

## Translation engine: Argos Translate

[Argos Translate](https://github.com/argosopentech/argos-translate) is an open-source neural machine translation framework written in Python.

Argos is not a single AI model. It is the software framework that manages and executes pre-trained neural translation models.

Argos uses [CTranslate2](https://github.com/OpenNMT/CTranslate2) as its inference engine and [SentencePiece](https://github.com/google/sentencepiece) for tokenization.

### Why Argos Translate?

Argos provides a complete translation environment with several useful capabilities:

- **Offline translation:** translations are performed locally, without relying on cloud services or external translation APIs.
- **Pre-trained language models:** ready-to-use models are available for many language pairs.
- **Language package management:** models can be downloaded, installed, imported and removed through an integrated package system.
- **Pivot translation:** when a direct language pair is unavailable, Argos can use an intermediate language to perform the translation. For example, it can translate from Spanish to French through English if the corresponding models are installed. This may reduce translation quality.
- **Automatic tokenization and sentence splitting:** Argos prepares text before sending it to the translation model.
- **Python integration:** its API makes it straightforward to integrate translation into other applications.
- **Local inference:** translation models run on the server's own hardware.

These features make Argos a convenient foundation for a dedicated translation server.

### Hardware and disk space requirements

Argos provides more than the translation engine itself. Its installation includes dependencies for machine translation, tokenization and natural language processing.

The core installation includes components such as CTranslate2 and SentencePiece. Depending on the Argos version and installation configuration, additional NLP components may also be installed.

Some optional components, such as Stanza and its PyTorch dependencies, or spaCy, can significantly increase the installation size. These packages are not necessarily installed in every configuration.

**Allow approximately 700–1,000 MB of downloads for Python dependencies as a conservative estimate.** This is not a fixed requirement: the actual amount depends on the operating system, CPU architecture, Python version and dependency versions selected during installation. Installed files and package caches may require additional disk space.

Language models are downloaded separately and require additional storage. The space needed depends on the language pairs installed.

For these reasons, rTranslator is intended to run as a dedicated translation service on a computer with sufficient storage and memory.

A machine with an SSD and adequate RAM is recommended. Small resource-constrained devices, such as basic LoRa nodes, are not the intended target for running the translation engine.

## Requirements

- Python 3.10 or newer.
- A working Reticulum installation/configuration.
- Sufficient disk space for Argos Translate and its dependencies.
- Sufficient memory and storage for the language models you intend to use.

rTranslator uses the standard Reticulum configuration (normally `~/.reticulum`). This allows it to use the Reticulum environment already configured on the system, including one shared with other RNS applications.

## Installation

Clone the project repository and move into the project directory:

```bash
git clone https://github.com/mirkoslr/rtranslator.git
cd rtranslator
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install rTranslator and its dependencies:

```bash
python -m pip install --upgrade pip
pip install .
```

> **Installation notice**
>
> rTranslator uses [Argos Translate](https://github.com/argosopentech/argos-translate) as its translation engine.
>
> Argos Translate is a complete neural machine translation framework, not just a lightweight translation library. Its dependencies include machine-learning and NLP components that can significantly increase installation size.
>
> Depending on your platform and the dependency versions selected by pip, expect several hundred megabytes of downloads. In some environments, the total can approach or exceed **1 GB**.
>
> Translation models are downloaded separately and require additional disk space.
>
> Make sure you have a stable Internet connection and sufficient disk space before installing rTranslator.

Check that the command-line application starts:

```bash
rtranslator --help
```

During development, you can also run the application from the project directory with:

```bash
python3 -m rtranslator.main --help
```

## First-time initialization

Before using rTranslator, initialize its local environment:

```bash
rtranslator --init
```

The command creates the application directory and the files it needs:

```text
~/.rtranslator/
├── identity
└── allowed_identities
```

- `identity` contains the Reticulum Identity used by this rTranslator installation.
- `allowed_identities` contains the Identity Hashes of clients permitted to use the translation service.

The command also displays the local Reticulum Identity Hash and the Translation Service Destination Hash.

Running `--init` again is safe: existing files are preserved, and the existing identity is reused. The command does not add any client to the access list automatically.

> **Keep your identity file private.** The `identity` file contains private cryptographic key material. Do not share it or publish it. Back it up securely if you need to preserve the node's identity.

## Identity and Destination Hash

rTranslator uses a Reticulum Identity to represent the local node cryptographically.

The `--init` command displays two different hashes:

- **Local Reticulum Identity Hash**: identifies the local Reticulum Identity.
- **Translation Service Destination Hash**: identifies the rTranslator translation destination derived from that identity and the destination name.

The Destination Hash is the value a remote client needs in order to address the translation service. It is not the same as the Identity Hash.

To display these values again after initialization, use:

```bash
rtranslator --print-identity
```

Keep the Identity file unchanged if you want the node to retain the same identity and Destination Hash.

## Client access control

By default, the translation service uses an allow list. Only clients whose Reticulum Identity Hash is present in `allowed_identities` are authorized.

The file is a plain-text list with one client Identity Hash per line. Blank lines and lines beginning with `#` are ignored.

Example `~/.rtranslator/allowed_identities`:

```text
# Authorized rTranslator clients
# Add one client Reticulum Identity Hash per line.
# Replace the example below with the actual Identity Hash of a client.
0123456789abcdef0123456789abcdef
```

The hash in this example is a placeholder, not a real client identity.

To authorize a client:

1. Ask the client operator to run `rtranslator --print-identity`.
2. Obtain the client's **Local Reticulum Identity Hash**.
3. Add that hash to the server's `allowed_identities` file, one per line.
4. Save the file and start (or restart) the rTranslator server.

Do not add the server's own Identity Hash unless you specifically intend to authorize that identity as a client.

An empty `allowed_identities` file means that no client is authorized.

## Running the translation service

Start a server with:

```bash
rtranslator --listen
```

The server loads the configured allow list and makes its translation destination available over Reticulum.

To use a different allow-list file, specify it with `--auth`:

```bash
rtranslator --listen --auth /path/to/allowed_identities
```

For testing, application-level allow-list authentication can be disabled with:

```bash
rtranslator --listen --no-auth
```

Use `--no-auth` only when you intentionally want to accept requests without the rTranslator allow-list check. Reticulum's link encryption and peer identity mechanisms remain separate from this application-level access-control setting.

`--auth` and `--no-auth` are server options and cannot be used together.

## Translating text

### Local translation

A local translation is performed by the Argos Translate engine on the current machine. Use the CLI help to see the available translation options:

```bash
rtranslator --help
```

### Remote translation

To send a translation request to a remote rTranslator service, provide its Translation Service Destination Hash with `--remote`:

```bash
rtranslator --remote <DESTINATION_HASH> --text "Hello, how are you?" --dest it
```

Replace `<DESTINATION_HASH>` with the Destination Hash printed by the remote server's `rtranslator --init` or `rtranslator --print-identity` command. The destination language code in this example is `it` (Italian).

The remote server performs the translation locally and returns the result to the client.

## Language packages

Argos Translate requires language packages to be installed locally on the node that performs the translation.

Use the language-management commands exposed by the CLI to list, install, import, download, or remove language packages:

```bash
rtranslator --help
```

For remote translation, the required language package must be available on the server.

Language models are separate from the Python dependencies and are not all installed automatically with rTranslator.

## rTranslator Client

A separate client-only project is being developed: **rtranslator-client**.

Unlike the full rTranslator application, rtranslator-client is designed to connect to existing translation servers without installing Argos Translate or downloading translation models.

The client project will provide:

- A command-line interface.
- Its own Reticulum Identity.
- Management of configured translation server Destinations.
- A graphical user interface.

The client communicates with rTranslator servers over Reticulum and delegates translation to the remote server.

See the [rtranslator-client repository](https://github.com/mirkoslr/rtranslator-client) for the standalone client application.

## Configuration files

| Path | Purpose |
|---|---|
| `~/.rtranslator/identity` | Local Reticulum Identity used by rTranslator |
| `~/.rtranslator/allowed_identities` | Allow list of client Identity Hashes |

Reticulum's own configuration is managed separately by Reticulum, normally under `~/.reticulum`.

## Help

Show the available commands and options:

```bash
rtranslator --help
```

---

rTranslator is built on [Argos Translate](https://github.com/argosopentech/argos-translate) and [Reticulum Network Stack](https://reticulum.network/). Refer to their respective project documentation for details about the translation engine and the underlying network.

## License

rTranslator is released under the [MIT License](LICENSE).

See the `LICENSE` file for the full license text.
