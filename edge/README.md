# Edge kit

What a repository puts in front of its content to take part in DAB, and what SURF's bulk channel puts in front of its copy. Both are plain nginx. The PoC runs them in Docker ([compose.yml](../compose.yml)).

## Files

| File | What it does |
|------|--------------|
| [nginx/conf.d/edge.conf](nginx/conf.d/edge.conf) | The origin's edge: three front servers (allow, throttle, block), the token lane, the default lane, rates and the redirect to the channel. |
| [nginx/snippets/front.conf](nginx/snippets/front.conf) | What every front server shares: the verifier check (`auth_request`), the licence `Link` header, robots.txt and the metadata. |
| [origin/robots.txt](origin/robots.txt), [origin/tdmrep.json](origin/tdmrep.json) | Signals generated from the terms file (`just signals`). Do not edit. |
| [channel/channel.conf](channel/channel.conf) | The proxy in front of the bulk channel: a rate limit for requests without a token. |

## Where rates live

All rates are in the nginx config, not in DAB:

- token lane: one bucket per checked-in bot (`zone=token`);
- default lane: per address, 20 r/s under allow and 2 r/s under throttle and block;
- channel: per address for requests without a token, 5 r/s with bursts of 20.

A repository changes them in its own config. DAB does not hand out rates.

## The redirect

A declared AI bot without a token that asks for a file the channel holds gets a 302 to the channel's copy. `just harvest` writes the map (`/etc/nginx/redirects/<provider>/<channel>.map`) and reloads nginx. The edge includes only its own provider's folder, so another provider's map cannot redirect its files. To turn the redirect off, leave the map include out of `edge.conf`.

## Limits per network (advice, not built)

A bot that spreads its requests over many addresses gets around a per-address limit. A repository can count per network instead: IPv4 /24 and IPv6 /48. In `edge.conf`, derive a network key and use it in `$strict_key`:

```nginx
# Approximate: the IPv6 pattern only matches addresses written out to three groups.
map $http_x_real_ip $network {
    ~^(?<net>\d+\.\d+\.\d+)\.\d+$          $net;   # IPv4 /24
    ~*^(?<net>[0-9a-f]+:[0-9a-f]+:[0-9a-f]+):  $net;   # IPv6 /48
    default                                $http_x_real_ip;
}

map $http_x_edge_rule $strict_key {
    allow   "";
    default "$http_x_edge_rule:$network";
}
```

The cost: everyone behind one network shares a budget. That hits campus NAT, mobile carriers and shared clouds. Use it on the throttle and block rules only, and set the rate with that in mind.
