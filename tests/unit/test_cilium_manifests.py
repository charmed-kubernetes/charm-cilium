"""Load the bundled Cilium and Hubble releases through the charm."""

from pathlib import Path

import pytest


RELEASES = ["1.16.19", "1.17.18", "1.18.17", "1.19.11", "1.20.5"]


@pytest.mark.parametrize("release", RELEASES)
def test_bundle_consumption(charm, harness, release):
    """Use the real loader, registry rewrite and charm patches, not just YAML parsing."""
    harness.disable_hooks()
    harness.update_config(
        {
            "release": release,
            "cluster-pool-ipv4-cidr": "10.40.0.0/16",
            "cluster-pool-ipv4-mask-size": "25",
            "tunnel-protocol": "geneve",
            "tunnel-port": "6082",
            "enable-cilium-metrics": True,
            "enable-session-affinity": True,
        }
    )
    cilium = [item.resource for item in charm.cilium_manifests.resources]
    hubble = [item.resource for item in charm.hubble_manifests.resources]
    config = next(
        item
        for item in cilium
        if item.kind == "ConfigMap" and item.metadata.name == "cilium-config"
    )
    assert config.data["enable-ipv4"] == "true"
    assert config.data["enable-ipv6"] == "false"
    assert config.data["kube-proxy-replacement"] == "false"
    assert config.data["ipam"] == "cluster-pool"
    assert config.data["datapath-mode"] == "veth"
    assert config.data["cluster-pool-ipv4-cidr"] == "10.40.0.0/16"
    assert config.data["cluster-pool-ipv4-mask-size"] == "25"
    assert config.data["tunnel-protocol"] == "geneve"
    assert config.data["tunnel-port"] == "6082"
    assert config.data["enable-session-affinity"] == "true"
    for items, name, container in (
        (cilium, "cilium", "cilium-agent"),
        (cilium, "cilium-operator", "cilium-operator"),
        (hubble, "hubble-relay", "hubble-relay"),
    ):
        workload = next(
            item
            for item in items
            if item.kind in ("DaemonSet", "Deployment") and item.metadata.name == name
        )
        image = next(
            item.image for item in workload.spec.template.spec.containers if item.name == container
        )
        assert image.startswith("ghcr.io/canonical/cdk/cilium/")
        assert f":v{release}@sha256:" in image
    assert any(item.kind == "CronJob" for item in cilium)
    assert any(item.kind == "Job" for item in cilium)
    assert not any(item.metadata.name == "hubble-ui" for item in hubble)


def test_default_bundles_are_loadable(charm):
    """The bundled fallback version must resolve for both components, including patches."""
    for manifests in (charm.cilium_manifests, charm.hubble_manifests):
        assert manifests.current_release in manifests.releases
        assert (
            manifests.current_release == Path(manifests.base_path / "version").read_text().strip()
        )
        assert list(manifests.resources)
