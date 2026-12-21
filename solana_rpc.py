"""Read-only Solana JSON-RPC helpers."""
import requests

DEFAULT_RPC="https://api.mainnet-beta.solana.com"

def get_mint_info(mint: str, rpc_url: str=DEFAULT_RPC):
    body={"jsonrpc":"2.0","id":1,"method":"getAccountInfo","params":[mint,{"encoding":"jsonParsed","commitment":"confirmed"}]}
    r=requests.post(rpc_url,json=body,timeout=20); r.raise_for_status()
    result=r.json().get("result",{}).get("value")
    if not result: raise ValueError("Mint account not found or RPC returned no account.")
    info=result.get("data",{}).get("parsed",{}).get("info",{})
    return {
        "owner_program":result.get("owner"),
        "mint_authority":info.get("mintAuthority"),
        "freeze_authority":info.get("freezeAuthority"),
        "decimals":info.get("decimals"),
        "supply_raw":info.get("supply"),
        "mint_authority_enabled":bool(info.get("mintAuthority")),
        "freeze_authority_enabled":bool(info.get("freezeAuthority"))
    }
