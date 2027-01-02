sa-bamboo
=========

Basic role for atlassian bamboo build server installation

Role installs Atlassian Bamboo Data Center from the official distribution
tarball (downloads are served by Atlassian without a login wall), creates
the `bamboo` user, lays out `/opt/atlassian/bamboo/<version>` with a
`current` symlink, wires the service unit (systemd on the mainline
platforms, OpenRC on alpine, legacy sysv init elsewhere) and starts the
server on port **8085**. Bamboo remote agents talk back to the server on
port **54663** (the role intentionally does not manage firewall rules —
pair it with sa-iptables/sa-nginx for that).

> **Licensing note**: Bamboo is a commercial Atlassian product. The role
> proves the service is genuinely alive (unit active + HTTP setup-wizard
> response on 8085), but Bamboo starts **unlicensed into the setup wizard**
> — full pipeline functionality requires applying a license through the
> wizard and is outside the scope of this role.

> **Version note**: the role historically defaulted to Bamboo 6.2.1
> (2018-era, long unsupported). The default is now the newest patch of the
> actively-patched **10.2 LTS line**, which runs on distro-tracked
> **OpenJDK 17**. The newest platform release (13.0.x, and 12.x) requires a
> newer JDK (13.0 requires **Java 25**, Java 21 support was removed), which
> is not shipped by the distro repositories of the supported platforms —
> override `bamboo_version` (and provide a matching `bamboo_java_package`)
> if you need that line. Every published Bamboo version can be installed
> through the same parameterized URL pattern.

Example of usage:

Simple

```YAML

     - {
         role: "sa-bamboo"
       }


```

Advanced

```YAML

     - {
         role: "sa-bamboo",
         bamboo_version: "10.2.16",
         bamboo_download_base_url: "https://product-downloads.atlassian.com/software/bamboo/downloads",
         bamboo_archive_sha256sum: "",   # empty skips the checksum check
         bamboo_download_timeout_seconds: 900,

         bamboo_base_install_dir: /opt/atlassian/bamboo,
         bamboo_home_dir: /home/bamboo,

         bamboo_java_package: openjdk-17-jdk,      # per-platform default
         bamboo_port: 8085,

         bamboo_jvm_minimum_memory: 512m,          # wired into the service
         bamboo_jvm_maximum_memory: 1g,            # unit via JAVA_OPTS
         bamboo_jvm_stack_size: 512k,

         option_configure_for_proxy: true,
         option_use_pregenerated_pem: true,
         option_serve_over_http: false,
         bamboo_domain: "vagrant.dev",
         bamboo_host: "bamboo"

       }


```

Reverse proxy option
--------------------

With `option_configure_for_proxy: true` the role additionally (legacy
behavior preserved, upgraded to the `community.general.xml` module):

- configures an nginx vhost for the bamboo host from the chosen template
  (`nginx_http_template` / `nginx_https_template`);
- for https, generates a self-signed certificate for
  `{{ bamboo_host }}.{{ bamboo_domain }}` (reused when already present) and
  a `dhparam.pem` (a pregenerated one is copied by default,
  `option_use_pregenerated_pem: false` generates a fresh 4096-bit one);
- patches `<install>/conf/server.xml` Tomcat connector (`scheme`,
  `proxyPort`) and, once the instance is provisioned, the `myBaseUrl` in
  `<home>/xml-data/configuration/administration.xml`;
- restarts bamboo so the patching takes effect.

This path assumes nginx is already installed and uses the debian-style
`sites-available/sites-enabled` layout (pair with `softasap.sa-nginx`).

Usage with ansible galaxy workflow
----------------------------------

If you installed the `sa-bamboo` role using the command


`
   ansible-galaxy install softasap.sa-bamboo
`

the role will be available in the folder `library/softasap.sa-bamboo`
Please adjust the path accordingly.

```YAML

     - {
         role: "softasap.sa-bamboo"
       }

```

Development / testing
---------------------

Molecule tests run through the repository Poetry environment:

```bash
poetry install
make molecule-libvirt            # default scenario: ubuntu2404, debian13,
                                 # rocky9, alpine319 (libvirt/KVM, 4096MB VMs)
make molecule-docker             # docker scenario: ubuntu2404 + ubuntu2604
```

The default scenario verifies the full GOLD acceptance: service active and
enabled, install symlink resolving to the pinned version, HTTP setup-wizard
marker on port 8085 — asserted across a service restart. The docker
scenario starts bamboo through its own control scripts (no systemd asserts)
and proves the same HTTP marker. Bamboo boots unlicensed into the setup
wizard; applying a license is a manual, post-deploy step.

Migration note (boilerplate upgrade, 2026-12-30)
------------------------------------------------

This role was migrated to the current sa-A-sample boilerplate. Dropped with
the migration: the dead Travis CI setup (`.travis.yml`, 20 per-distro
`tests/Dockerfile.*` images, `initctl_faker`/`setup` harness), the pipenv
environment (replaced by Poetry), and the legacy prudentia-based
`box-example` bootstrap flow (replaced by env-driven `ansible-playbook`
scripts + galaxy `init_galaxy.sh`). The bamboo install logic itself was
upgraded, not removed: user/install layout, init detection, proxy patching,
self-signed cert helper all remain.

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Reach us:

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)

Discover other roles at  http://www.softasap.com/roles/registry_generated.html

visit our blog at http://www.softasap.com/blog/archive.html
