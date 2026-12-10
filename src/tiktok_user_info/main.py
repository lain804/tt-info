lazy from bs4 import BeautifulSoup
lazy from curl_cffi import (
    requests,
    CurlOpt
)
lazy from loguru import logger
lazy from tiktok_user_info.constants import (
    EXIT_SUCCESS,
    EXIT_FAILURE,
    USER_AGENT
)
lazy import fastsimdjson as json
lazy import jmespath

lazy import argparse

class Args(argparse.Namespace):
    profile: str
    keep_bloat: bool

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("profile",type=str)

    args = parser.parse_args(namespace=Args())

    if not "tiktok.com" in args.profile:
        args.profile = args.profile.strip()
        args.profile.removeprefix("@")
        args.profile = "https://www.tiktok.com/@" + args.profile

    r = requests.get(
        url=args.profile,
        headers={
            "User-Agent": USER_AGENT
        },
        curl_options={
            # THIS MAKES IT SO CURL DEFAULTS TO HTTPS INSTEAD OF HTTP WHEN NO URL SCHEMA IS PROVIDED :)
            CurlOpt.DEFAULT_PROTOCOL: "https"
        }
    )
    r.raise_for_status()

    soup = BeautifulSoup(r.text,"lxml")

    rehydration_data = soup.find("script", id="__UNIVERSAL_DATA_FOR_REHYDRATION__")

    if not rehydration_data:
        logger.error("Failed to find rehydration data")
        exit(EXIT_FAILURE)

    rehydration_data = json.loads(rehydration_data.text)

    user_detail = jmespath.search('__DEFAULT_SCOPE__."webapp.user-detail"', rehydration_data)
    if user_detail is None:
        logger.error("Failed to find user detail")
        exit(EXIT_FAILURE)

    search_expressions = ["userInfo.user.id", "userInfo.user.secUid"]

    for i, search_expression in enumerate(search_expressions):
        alternative_user_value = jmespath.search(search_expression, user_detail)
        if alternative_user_value:
            user_detail = {
                f"permalink_{len(search_expressions)-i}": f"https://www.tiktok.com/@{alternative_user_value}",
                **user_detail
            }

    print(json.dumps(user_detail, indent=4))

if __name__ == "__main__":
    main()
