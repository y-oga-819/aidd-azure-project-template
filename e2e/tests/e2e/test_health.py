from playwright.sync_api import Page, expect


def test_画面を開くと_API_の状態が表示される(page: Page) -> None:
    """HEALTH-2

    イメージが起動し、決めたポートで待ち受け、Angular のビルド成果物が置かれ、
    画面が相対パスで API に届くことを、Azure に載せる前にまとめて確かめるため。
    """
    page.goto("/")

    expect(page.get_by_test_id("api-status")).to_have_text("ok")
