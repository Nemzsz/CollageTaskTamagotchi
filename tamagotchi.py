import tkinter as tk
import time
import random
from PIL import Image, ImageTk
import pygame
pygame.mixer.init()
class Tamagotchi:
    def __init__(self):
        self.hunger = 50
        self.thirst = 50
        self.energy = 70
        self.happiness = 60
        self.alive = True
        self.message = "Привет!"
        self.was_tired = False
        self.death_reason = ""
        self.death_sound_played = False

    def feed(self, amount=20):
        if not self.alive:
            return
        self.hunger += amount
        if self.hunger > 100:
            self.hunger = 100
        self.message = "Когда я ем - я глух и нем"

    def give_water(self, amount=20):
        if not self.alive:
            return
        self.thirst += amount
        if self.thirst > 100:
            self.thirst = 100
        self.message = "Буль"

    def play(self, time_param=15):
        if not self.alive:
            return
        self.happiness += time_param
        self.energy -= 10
        if self.happiness > 100:
            self.happiness = 100
        if self.energy < 0:
            self.energy = 0
        self.message = "Давай играть!"

    def sleep(self, hours=30):
        if not self.alive:
            return
        self.energy += hours
        if self.energy > 100:
            self.energy = 100
        self.message = "Однажды я видел очень старый сон..."

    def update(self):
        pass
class Game:
    def __init__(self):
        self.pet = Tamagotchi()
        self.root = tk.Tk()
        self.root.title("Тамагочи")
        self.root.geometry("400x600")
        self.load_sounds()
        self.sound_playing = False
        self.death_sound_played = False
        self.pet_images = self.load_pet_images()
        self.backgrounds = self.load_backgrounds()
        self.current_background = None
        self.canvas = tk.Canvas(self.root, width=400, height=600)
        self.canvas.pack(fill="both", expand=True)
        self.bg_image_on_canvas = None
        self.content_frame = tk.Frame(self.root, bg="")
        self.content_frame.place(relx=0.5, rely=0.45, anchor="center")
        self.create_widgets()
        self.update_display()
        self.update_game()
        self.root.mainloop()

    def load_sounds(self):
        try:
            pygame.mixer.music.load("MuzikaSpat.mp3")
            print("Звук сна загружен успешно!")
        except Exception as e:
            print(f"Ошибка загрузки звука сна: {e}")
            print("что то не так с звуком")
        self.death_sound = None

    def load_death_sound(self):
        if self.death_sound is None:
            try:
                self.death_sound = pygame.mixer.Sound("Pomer.mp3")
            except Exception as e:
                print(f"что то не так: {e}")
                print("проверить файл звука в папке")
                self.death_sound = None

    def play_death_sound(self):
        self.load_death_sound()
        if self.death_sound and not self.death_sound_played:
            if self.sound_playing:
                pygame.mixer.music.stop()
                self.sound_playing = False
            self.death_sound.play()
            self.death_sound_played = True

    def load_pet_images(self):
        images = {}
        try:
            po_img = Image.open("Po.jpg")
            po_img = po_img.resize((130, 130), Image.Resampling.LANCZOS)
            images["spokoinyi"] = ImageTk.PhotoImage(po_img)

            po_golod_img = Image.open("PoGolod.jpg")
            po_golod_img = po_golod_img.resize((130, 130), Image.Resampling.LANCZOS)
            images["golodnyi"] = ImageTk.PhotoImage(po_golod_img)

            po_sad_img = Image.open("PoNeChastye.jpg")
            po_sad_img = po_sad_img.resize((130, 130), Image.Resampling.LANCZOS)
            images["grustnyi"] = ImageTk.PhotoImage(po_sad_img)

            po_tired_img = Image.open("PoUstal.png")
            po_tired_img = po_tired_img.resize((130, 130), Image.Resampling.LANCZOS)
            images["ustalyi"] = ImageTk.PhotoImage(po_tired_img)

            oi_img = Image.open("oi.jpg")
            oi_img = oi_img.resize((150, 150), Image.Resampling.LANCZOS)
            images["dead_hunger"] = ImageTk.PhotoImage(oi_img)

        except FileNotFoundError as e:
            print(f"Что то не так с фото: {e}")
            images = {
                "spokoinyi": None,
                "golodnyi": None,
                "grustnyi": None,
                "ustalyi": None,
                "dead_hunger": None
            }
        return images

    def load_backgrounds(self):
        backgrounds = {}
        bg_files = {
            "golod": "GolodFon.jpg",
            "son": "SonFon.jpg",
            "schastie": "ShasFon.jpg",
            "zhazhda": "ZazdaFon.jpg",
            "default": "Po.jpg"
        }
        for bg_type, filename in bg_files.items():
            try:
                bg_img = Image.open(filename)
                bg_img = bg_img.resize((400, 600), Image.Resampling.LANCZOS)
                backgrounds[bg_type] = ImageTk.PhotoImage(bg_img)
                print(f"Фон '{bg_type}' загружен: {filename}")
            except FileNotFoundError:
                print(f"Фоновое изображение не найдено: {filename}")
                backgrounds[bg_type] = None

        return backgrounds

    def get_current_background(self):
        if not self.pet.alive:
            if self.pet.death_reason == "hunger":
                return self.backgrounds.get("golod")
            return self.backgrounds.get("schastie")
        if self.pet.energy < 30:
            return self.backgrounds.get("son")
        elif self.pet.hunger < 50:
            return self.backgrounds.get("golod")
        elif self.pet.thirst < 50:
            return self.backgrounds.get("zhazhda")
        elif self.pet.happiness < 50:
            return self.backgrounds.get("schastie")
        elif (self.pet.hunger > 80 and self.pet.thirst > 80 and
              self.pet.energy > 80 and self.pet.happiness > 80):
            return self.backgrounds.get("schastie")
        else:
            return self.backgrounds.get("schastie")

    def get_current_image(self):
        if not self.pet.alive:
            if self.pet.death_reason == "hunger":
                if not self.pet.death_sound_played:
                    self.play_death_sound()
                    self.pet.death_sound_played = True
                return self.pet_images.get("dead_hunger")
            return self.pet_images.get("spokoinyi")
        current_image = None
        was_tired = self.pet.energy < 30

        if was_tired:
            current_image = self.pet_images["ustalyi"]
            self.pet.was_tired = True
        elif self.pet.hunger < 50 or self.pet.thirst < 50:
            current_image = self.pet_images["golodnyi"]
        elif self.pet.happiness < 50:
            current_image = self.pet_images["grustnyi"]
        elif (self.pet.hunger > 80 and self.pet.thirst > 80 and
              self.pet.energy > 80 and self.pet.happiness > 80):
            current_image = self.pet_images["spokoinyi"]
        else:
            current_image = self.pet_images["spokoinyi"]

        self.manage_sound(was_tired, self.pet.was_tired)

        return current_image

    def manage_sound(self, is_tired_now, was_tired_before):
        if pygame.mixer.music and self.pet.alive:
            if is_tired_now:
                if not self.sound_playing:
                    pygame.mixer.music.play(-1)
                    self.sound_playing = True
            else:
                if self.sound_playing and was_tired_before:
                    pygame.mixer.music.stop()
                    self.sound_playing = False
                    self.pet.was_tired = False

    def create_widgets(self):
        self.title_label = tk.Label(self.content_frame, text="МОЙ ТАМАГОЧИ", font=("Arial", 18, "bold"), bg="white")
        self.title_label.pack(pady=(0, 10))
        self.image_label = tk.Label(self.content_frame, bg="white")
        self.image_label.pack(pady=5)
        self.message_label = tk.Label(self.content_frame, text=self.pet.message, font=("Arial", 11), bg="lightyellow", width=28, height=1, relief="solid", bd=1)
        self.message_label.pack(pady=8)
        self.params_frame = tk.Frame(self.content_frame, bg="white")
        self.params_frame.pack(pady=8)

        hunger_frame = tk.Frame(self.params_frame, bg="white")
        hunger_frame.grid(row=0, column=0, padx=8, pady=3)
        tk.Label(hunger_frame, text="Голод:", font=("Arial", 9), bg="white").pack()
        self.hunger_label = tk.Label(hunger_frame, text=f"{self.pet.hunger}", font=("Arial", 10, "bold"), bg="white")
        self.hunger_label.pack()

        thirst_frame = tk.Frame(self.params_frame, bg="white")
        thirst_frame.grid(row=0, column=1, padx=8, pady=3)
        tk.Label(thirst_frame, text="Жажда:", font=("Arial", 9), bg="white").pack()
        self.thirst_label = tk.Label(thirst_frame, text=f"{self.pet.thirst}", font=("Arial", 10, "bold"), bg="white")
        self.thirst_label.pack()

        energy_frame = tk.Frame(self.params_frame, bg="white")
        energy_frame.grid(row=0, column=2, padx=8, pady=3)
        tk.Label(energy_frame, text="Энергия:", font=("Arial", 9), bg="white").pack()
        self.energy_label = tk.Label(energy_frame, text=f"{self.pet.energy}", font=("Arial", 10, "bold"), bg="white")
        self.energy_label.pack()

        happy_frame = tk.Frame(self.params_frame, bg="white")
        happy_frame.grid(row=0, column=3, padx=8, pady=3)
        tk.Label(happy_frame, text="Счастье:", font=("Arial", 9), bg="white").pack()
        self.happy_label = tk.Label(happy_frame, text=f"{self.pet.happiness}", font=("Arial", 10, "bold"), bg="white")
        self.happy_label.pack()

        self.button_frame = tk.Frame(self.content_frame, bg="white")
        self.button_frame.pack(pady=12)
        row1 = tk.Frame(self.button_frame, bg="white")
        row1.pack(pady=2)

        self.feed_btn = tk.Button(row1, text="Покормить", command=self.feed, width=10, height=1, font=("Arial", 9))
        self.feed_btn.pack(side=tk.LEFT, padx=4)

        self.drink_btn = tk.Button(row1, text="Напоить", command=self.give_water, width=10, height=1, font=("Arial", 9))
        self.drink_btn.pack(side=tk.LEFT, padx=4)

        row2 = tk.Frame(self.button_frame, bg="white")
        row2.pack(pady=2)

        self.play_btn = tk.Button(row2, text="Поиграть", command=self.play, width=10, height=1, font=("Arial", 9))
        self.play_btn.pack(side=tk.LEFT, padx=4)

        self.sleep_btn = tk.Button(row2, text="Спать", command=self.sleep, width=10, height=1, font=("Arial", 9))
        self.sleep_btn.pack(side=tk.LEFT, padx=4)

        self.exit_frame = tk.Frame(self.content_frame, bg="white")
        self.exit_frame.pack(pady=8)

        self.exit_btn = tk.Button(self.exit_frame, text="Выход", command=self.exit_game, bg="#ff6b6b", fg="white", width=8, height=1, font=("Arial", 9))
        self.exit_btn.pack()

    def update_background(self):
        new_background = self.get_current_background()
        if new_background != self.current_background:
            self.current_background = new_background
            if self.bg_image_on_canvas:
                self.canvas.delete(self.bg_image_on_canvas)
            if new_background:
                self.bg_image_on_canvas = self.canvas.create_image(
                    0, 0, image=new_background, anchor="nw"
                )
                self.update_text_backgrounds()
            else:
                self.canvas.configure(bg="white")

    def update_text_backgrounds(self):
        widgets = [
            self.content_frame,
            self.message_label.master,
            self.params_frame,
            self.hunger_label,
            self.thirst_label,
            self.energy_label,
            self.happy_label
        ]

        for widget in widgets:
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    try:
                        child.configure(bg="white")
                    except:
                        pass
            try:
                widget.configure(bg="white")
            except:
                pass

    def disable_buttons(self):
        self.feed_btn.config(state=tk.DISABLED, bg="#cccccc")
        self.drink_btn.config(state=tk.DISABLED, bg="#cccccc")
        self.play_btn.config(state=tk.DISABLED, bg="#cccccc")
        self.sleep_btn.config(state=tk.DISABLED, bg="#cccccc")

    def feed(self):
        self.pet.feed(20)
        self.update_display()

    def give_water(self):
        self.pet.give_water(20)
        self.update_display()

    def play(self):
        self.pet.play(15)
        self.update_display()

    def sleep(self):
        self.pet.sleep(30)
        self.update_display()

    def exit_game(self):
        if self.sound_playing:
            pygame.mixer.music.stop()
        if self.death_sound:
            self.death_sound.stop()
        self.root.destroy()

    def update_display(self):
        self.update_background()
        self.hunger_label.config(text=f"{self.pet.hunger}")
        self.thirst_label.config(text=f"{self.pet.thirst}")
        self.energy_label.config(text=f"{self.pet.energy}")
        self.happy_label.config(text=f"{self.pet.happiness}")
        current_image = self.get_current_image()
        if current_image:
            self.image_label.config(image=current_image, bg="white")
        else:
            self.image_label.config(text="[Питомец]", font=("Arial", 9), bg="white")

        if not self.pet.alive and self.pet.death_reason == "hunger":
            self.message_label.config(text="Ой...вы потеряли тамагочи", font=("Arial", 11, "bold"), bg="#ffcccc")
            self.title_label.config(text="ТАМАГОЧИ УМЕР", fg="red")
        elif not self.pet.alive:
            self.message_label.config(text=self.pet.message, bg="#e0e0e0")
            self.title_label.config(text="ТАМАГОЧИ УМЕР", fg="gray")
        else:
            self.message_label.config(text=self.pet.message)
            if self.pet.happiness > 70:
                self.message_label.config(bg="#d4edda")
            elif self.pet.happiness > 40:
                self.message_label.config(bg="#fff3cd")
            else:
                self.message_label.config(bg="#f8d7da")
            self.title_label.config(text="МОЙ ТАМАГОЧИ", fg="black")

    def update_game(self):
        self.pet.update()
        if self.pet.alive:
            self.pet.hunger -= random.randint(1, 3)
            self.pet.thirst -= random.randint(1, 3)
            self.pet.energy -= 1
            self.pet.happiness -= random.randint(0, 2)
            if self.pet.hunger < 0: self.pet.hunger = 0
            if self.pet.thirst < 0: self.pet.thirst = 0
            if self.pet.energy < 0: self.pet.energy = 0
            if self.pet.happiness < 0: self.pet.happiness = 0
            if self.pet.hunger == 0:
                self.pet.alive = False
                self.pet.death_reason = "hunger"
                self.pet.message = "Ой...вы потеряли тамагочи"
                if self.sound_playing:
                    pygame.mixer.music.stop()
                    self.sound_playing = False
                self.disable_buttons()
            elif self.pet.thirst == 0:
                self.pet.alive = False
                self.pet.death_reason = "thirst"
                self.pet.message = "Смерть от обезвоживания"
                if self.sound_playing:
                    pygame.mixer.music.stop()
                    self.sound_playing = False
                self.disable_buttons()
            if self.pet.alive:
                if self.pet.energy < 30:
                    self.pet.message = "Я устал..."
                elif self.pet.hunger < 20:
                    self.pet.message = "Я голодный"
                elif self.pet.thirst < 20:
                    self.pet.message = "Я хочу пить!"

            self.update_display()
        self.root.after(3000, self.update_game)
if __name__ == "__main__":
    try:
        import pygame
        game = Game()
    except ImportError:
        print("Пайгейм шалит, переустановть")
