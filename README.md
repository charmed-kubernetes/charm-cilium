# Cilium Charm

Cilium is open source software for transparently securing the network connectivity 
between application services deployed using Linux container management platforms. 
At the foundation of Cilium is a new Linux kernel technology called eBPF, which 
enables the dynamic insertion of powerful security visibility and control logic 
within Linux itself.

This charm will deploy Cilium as a background service, and configure CNI for
use with Cilium, on any principal charm that implements the [kubernetes-cni][]
interface.

**Disclaimer:** This is an experimental proof-of-concept charm for using Cilium with
Charmed Kubernetes.

[kubernetes-cni]: https://github.com/juju-solutions/interface-kubernetes-cni

## Cilium releases and upgrades

When `release` is unset, the charm deploys the version in `upstream/cilium/version`,
Cilium **1.16.19**, the latest patch of the previous default 1.16.10. Cilium
1.17.18, 1.18.17, 1.19.11 and 1.20.5 are bundled for explicit selection; 1.20.5 is
the only bundled line whose [upstream compatibility matrix](https://github.com/cilium/cilium/blob/v1.20.5/Documentation/network/kubernetes/compatibility.rst)
lists Kubernetes 1.36.

Cilium only supports [upgrades between consecutive minor releases](https://github.com/cilium/cilium/blob/v1.20.5/Documentation/operations/upgrade-warning.rst),
starting from the latest patch of the current minor. The charm does not check
this; set `release` one step at a time and wait for every agent and operator to
become ready before the next step:

```text
1.16.10 -> 1.16.19 -> 1.17.18 -> 1.18.17 -> 1.19.11 -> 1.20.5
```

Read each minor's [upgrade notes](https://github.com/cilium/cilium/blob/v1.20.5/Documentation/operations/upgrade.rst)
before setting it.

### Manifest provenance

`upstream/cilium` contains the agent, operator, Envoy, RBAC, Hubble server/peer
and certificate-generation resources. `upstream/hubble` contains only Hubble
relay from the same Cilium chart, so its version follows the Cilium release.
The Hubble CLI resource is fetched separately by `fetch-resources.sh`.

`upstream/values.yaml` keeps the charm's IPv4-only, kube-proxy, cluster-pool and
VXLAN networking model and sets `upgradeCompatibility: "1.16"`, so 1.17 and later
bundles keep the 1.16 defaults (for example `enable-policy-secrets-sync` stays
off) on clusters upgraded from 1.16.

Render new released chart versions with Helm 3:

```sh
python3 upstream/update.py <version>...
```

## Developers

### Building
To build the Cilium charm:
```
charmcraft pack
```

### Deploying
After you've built the Cilium charm, you can deploy Charmed Kubernetes with Cilium
using the provided overlay:
```
juju deploy charmed-kubernetes --overlay overlay.yaml
```

## Other resources

- See the [Juju SDK documentation](https://juju.is/docs/sdk) for more information about developing and improving charms.
