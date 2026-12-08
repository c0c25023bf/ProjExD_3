import math
import os
import random
import sys
import time
import pygame as pg

WIDTH = 1100  # ゲームウィンドウの幅
HEIGHT = 650  # ゲームウィンドウの高さ
NUM_OF_BOMBS = 5  # 爆弾の数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    オブジェクトが画面内or画面外を判定し，真理値タプルを返す関数
    引数：こうかとんや爆弾，ビームなどのRect
    戻り値：横方向，縦方向のはみ出し判定結果（画面内：True／画面外：False）
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


class Bird:
    """
    ゲームキャラクター（こうかとん）に関するクラス
    """
    delta = {  # 押下キーと移動量の辞書
        pg.K_UP: (0, -5),
        pg.K_DOWN: (0, +5),
        pg.K_LEFT: (-5, 0),
        pg.K_RIGHT: (+5, 0),
    }
    img0 = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    img = pg.transform.flip(img0, True, False)  # デフォルトのこうかとん（右向き）
    imgs = {  # 0度から反時計回りに定義
        (+5, 0): img,  # 右
        (+5, -5): pg.transform.rotozoom(img, 45, 0.9),  # 右上
        (0, -5): pg.transform.rotozoom(img, 90, 0.9),  # 上
        (-5, -5): pg.transform.rotozoom(img0, -45, 0.9),  # 左上
        (-5, 0): img0,  # 左
        (-5, +5): pg.transform.rotozoom(img0, 45, 0.9),  # 左下
        (0, +5): pg.transform.rotozoom(img, -90, 0.9),  # 下
        (+5, +5): pg.transform.rotozoom(img, -45, 0.9),  # 右下
    }

    def __init__(self, xy: tuple[int, int]):
        """
        こうかとん画像Surfaceを生成する
        引数 xy：こうかとん画像の初期位置座標タプル
        """
        self.img = __class__.imgs[(+5, 0)]
        self.rct: pg.Rect = self.img.get_rect()
        self.rct.center = xy
        self.dire = (+5, 0)  # こうかとんの向き（初期は右向き）

    def change_img(self, num: int, screen: pg.Surface):
        """
        こうかとん画像を切り替え，画面に転送する
        引数1 num：こうかとん画像ファイル名の番号
        引数2 screen：画面Surface
        """
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/{num}.png"), 0, 0.9)
        screen.blit(self.img, self.rct)

    def update(self, key_lst: list[bool], screen: pg.Surface):
        """
        押下キーに応じてこうかとんを移動させる
        引数1 key_lst：押下キーの真理値リスト
        引数2 screen：画面Surface
        """
        sum_mv = [0, 0]
        for k, mv in __class__.delta.items():
            if key_lst[k]:
                sum_mv[0] += mv[0]
                sum_mv[1] += mv[1]
        self.rct.move_ip(sum_mv)
        if check_bound(self.rct) != (True, True):
            self.rct.move_ip(-sum_mv[0], -sum_mv[1])
        if not (sum_mv[0] == 0 and sum_mv[1] == 0):
            self.img = __class__.imgs[tuple(sum_mv)]
            self.dire = tuple(sum_mv)  # 演習4：移動した向きを記録
        screen.blit(self.img, self.rct)


class Beam:
    """
    こうかとんが放つビームに関するクラス
    """

    def __init__(self, bird: "Bird"):
        """
        ビーム画像Surfaceを生成する
        引数 bird：ビームを放つこうかとん（Birdインスタンス）
        """
        dire = bird.dire  # 演習4:こうかとんの向きベクトルを取得
        self.vx, self.vy = dire  # 演習4:こうかとんが向いている方向に飛ばす
        angle = math.degrees(math.atan2(-self.vy, self.vx))  # 演習4:向きを角度（度）に変換
        self.img = pg.transform.rotozoom(pg.image.load(f"fig/beam.png"), angle, 1.0)  # 演習4:向きに合わせて回転
        self.rct = self.img.get_rect()
        self.rct.centerx = bird.rct.centerx + bird.rct.width*self.vx/5
        self.rct.centery = bird.rct.centery + bird.rct.height*self.vy/5

    def update(self, screen: pg.Surface):
        """
        ビームを速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        if check_bound(self.rct) == (True, True):
            self.rct.move_ip(self.vx, self.vy)
            screen.blit(self.img, self.rct)


class Bomb:
    """
    爆弾に関するクラス
    """

    def __init__(self, color: tuple[int, int, int], rad: int):
        """
        引数に基づき爆弾円Surfaceを生成する
        引数1 color：爆弾円の色タプル
        引数2 rad：爆弾円の半径
        """
        self.img = pg.Surface((2 * rad, 2 * rad))
        pg.draw.circle(self.img, color, (rad, rad), rad)
        self.img.set_colorkey((0, 0, 0))
        self.rct = self.img.get_rect()
        self.rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        self.vx, self.vy = +5, +5

    def update(self, screen: pg.Surface):
        """
        爆弾を速度ベクトルself.vx, self.vyに基づき移動させる
        引数 screen：画面Surface
        """
        yoko, tate = check_bound(self.rct)
        if not yoko:
            self.vx *= -1
        if not tate:
            self.vy *= -1
        self.rct.move_ip(self.vx, self.vy)
        screen.blit(self.img, self.rct)
class Score:#演習1
    """
    打ち落とした爆弾の数（スコア）を表示するクラス
    """

    def __init__(self):
        """
        フォント・文字色・スコアの初期値を設定し，画面左下に表示する文字列Surfaceを生成する
        """
        self.score = 0  # スコアの初期値
        self.font = pg.font.Font(None, 50)  # デフォルトフォント，サイズ50
        self.text = self.font.render(f"Score: {self.score}", True, (0, 0, 255))  # 青色の文字Surface
        self.img = self.font.render(f"Score: {self.score}", 0, (0, 0, 255))  # Rect取得用のSurface
        self.rct = self.img.get_rect()
        self.rct.center = (100, HEIGHT - 50)  # 画面左下に配置

    def update(self, screen: pg.Surface):
        """
        現在のスコアを表示する文字列Surfaceを生成し，画面に転送する
        引数 screen：画面Surface
        """
        self.text = self.font.render(f"Score: {self.score}", True, (0, 0, 255))  # 最新スコアで文字Surfaceを作り直す
        screen.blit(self.text, self.rct)  # 画面に描画
class Explosion:#演習3
    """
    爆発エフェクトに関するクラス
    """
    def __init__(self, bomb: "Bomb", life: int = 30):
        """
        爆発画像と上下左右反転画像のSurfaceリストを生成し，爆弾の位置に配置する
        引数1 bomb：爆発した爆弾（Bombインスタンス）
        引数2 life：爆発の表示時間（フレーム数）
        """
        img = pg.image.load("fig/explosion.gif")
        self.imgs = [img, pg.transform.flip(img, True, True)]  # 元画像と上下左右反転画像
        self.img = self.imgs[0]
        self.rct = self.img.get_rect()
        self.rct.center = bomb.rct.center
        self.life = life

    def update(self, screen: pg.Surface):
        """
        爆発経過時間lifeを1減らし，正なら画像を交互に切り替えて描画する
        引数 screen：画面Surface
        """
        self.life -= 1
        if self.life > 0:
            self.img = self.imgs[self.life // 10 % 2]  # 10フレームごとに切り替え
            screen.blit(self.img, self.rct)
class InvincibleTimer:  # 追加機能2
    """
    無敵状態の残り秒数を画面左上に表示するクラス
    """

    def __init__(self, tmr):
        """
        日本語フォントを設定し，表示位置を画面左上にする
        引数 tmr：経過フレーム数
        """
        self.font = pg.font.SysFont("meiryo", 40)  # 日本語を表示できるフォント
        self.text = self.font.render(f"無敵状態: {tmr}", True, (0, 0, 0))
        self.rct = self.text.get_rect()
        self.rct.topleft = (10, 10)  # 画面左上

    def update(self, screen: pg.Surface, tmr):
        """
        無敵時間中（tmr < 500）だけ，残り秒数の文字列Surfaceを生成して画面に転送する
        引数1 screen：画面Surface
        引数2 tmr：経過フレーム数
        """
        if tmr < 500:
            sec = (500 - tmr + 49) // 50  # 残りフレーム数を秒に変換（切り上げ）
            self.text = self.font.render(f"無敵状態: 残り{sec}秒", True, (0, 0, 0))
            screen.blit(self.text, self.rct)

def main():
    """
    ゲームの初期化とメインループを実行する
    こうかとんをキーで操作し，ビームで爆弾を打ち落とす．爆弾に当たるとゲームオーバー
    """
    pg.display.set_caption("たたかえ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")
    invincible_timer = InvincibleTimer(0)
    bird = Bird((300, 200))
    # bomb = Bomb((255, 0, 0), 10)
    bombs = [Bomb((255, 0, 0), 10) for _ in range(NUM_OF_BOMBS)]  # 複数の爆弾を生成
    score = Score() #演習1
    explosion = []  # 演習3爆発エフェクトのリスト
    multibeam = []  # 演習2複数のビームを管理するリスト
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                return
            if event.type == pg.KEYDOWN and event.key == pg.K_SPACE:
                # スペースキー押下でBeamクラスのインスタンス生成
                multibeam.append(Beam(bird))
        screen.blit(bg_img, [0, 0])
        for bomb in bombs:
            # こうかとんと爆弾の衝突判定（ゲームオーバー）
            if bird.rct.colliderect(bomb.rct) and tmr >= 500:
                bird.change_img(8, screen)
                fonto = pg.font.Font(None, 80)
                txt = fonto.render("GAME OVER", True, (255, 0, 0))
                screen.blit(txt, [WIDTH//2-150, HEIGHT//2])
                pg.display.update()
                time.sleep(1)
                return
        for i, bomb in enumerate(bombs):
            # ビームと爆弾の衝突判定
            for j, beam in enumerate(multibeam):
                if beam is not None and beam.rct.colliderect(bomb.rct):
                    multibeam[j] = None  # ビームを消す
                    explosion.append(Explosion(bomb))  # 演習3爆発エフェクトを追加
                    bombs[i] = None  # 爆弾を消す
                    bird.change_img(6, screen)
                    score.score += 1  # 演習1スコアを増加
                    break  # この爆弾は消えたので次の爆弾へ
        bombs = [bomb for bomb in bombs if bomb is not None]  # Noneの爆弾を除外
        multibeam = [beam for beam in multibeam if beam is not None]  # Noneのビームを除外
        # 画面外に出たビームをリストから削除
        multibeam = [beam for beam in multibeam if check_bound(beam.rct) == (True, True)]
        score.update(screen)  # 演習1スコアを画面に表示
        invincible_timer.update(screen, tmr)  # 追加機能2無敵状態の残り秒数を表示
        explosion = [exp for exp in explosion if exp.life > 0]  # 演習3終わった爆発を除外
        for exp in explosion:
            exp.update(screen)  # 演習3爆発エフェクトを更新
        key_lst = pg.key.get_pressed()
        bird.update(key_lst, screen)
        for beam in multibeam:
            beam.update(screen)  # 残っているビームを移動・描画
        for bomb in bombs:
            bomb.update(screen)  # 爆弾が存在する場合のみupdateを呼び出す
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
