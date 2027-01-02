import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_java_installed(host):
    java = host.file('/usr/bin/java')

    assert java.exists
    assert java.user == 'root'


def test_bamboo_user(host):
    assert host.user('bamboo').exists


def test_bamboo_layout(host):
    assert host.file('/opt/atlassian/bamboo/current').is_symlink
    assert host.file('/opt/atlassian/bamboo/current/bin/start-bamboo.sh').exists
    assert host.file('/opt/atlassian/bamboo/current/bin/stop-bamboo.sh').exists
