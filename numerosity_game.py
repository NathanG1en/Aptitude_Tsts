import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (70, 130, 180)
GREEN = (34, 139, 34)
RED = (220, 20, 60)
LIGHT_GRAY = (211, 211, 211)
DARK_GRAY = (169, 169, 169)
YELLOW = (255, 215, 0)

# Fonts
TITLE_FONT = pygame.font.Font(None, 48)
LARGE_FONT = pygame.font.Font(None, 72)
MEDIUM_FONT = pygame.font.Font(None, 42)
SMALL_FONT = pygame.font.Font(None, 32)


class NumerosityGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Numerosity - Numerical Reasoning Test")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.score = 0
        self.level = 1
        self.time_limit = 180  # 3 minutes in seconds
        self.start_time = pygame.time.get_ticks()
        self.feedback = ""
        self.feedback_timer = 0
        self.feedback_color = BLACK
        self.game_over = False
        
        # Selection state
        self.selected_numbers = []
        self.selected_indices = []
        
        # Generate first problem
        self.generate_problem()
    
    def get_difficulty_params(self):
        """Returns difficulty parameters based on current level"""
        if self.level <= 3:
            # Level 1-3: Addition only, 4 numbers
            return {
                'num_choices': 4,
                'operations': ['+'],
                'max_number': 20
            }
        elif self.level <= 6:
            # Level 4-6: Addition and subtraction, 5 numbers
            return {
                'num_choices': 5,
                'operations': ['+', '-'],
                'max_number': 30
            }
        elif self.level <= 9:
            # Level 7-9: Add multiplication, 6 numbers
            return {
                'num_choices': 6,
                'operations': ['+', '-', '*'],
                'max_number': 50
            }
        else:
            # Level 10+: All operations, 6 numbers
            return {
                'num_choices': 6,
                'operations': ['+', '-', '*', '/'],
                'max_number': 100
            }
    
    def generate_problem(self):
        """Generate a new problem based on current difficulty"""
        params = self.get_difficulty_params()
        
        # Choose operation
        self.operation = random.choice(params['operations'])
        
        # Generate two numbers that will be the correct answer
        if self.operation == '+':
            num1 = random.randint(1, params['max_number'] // 2)
            num2 = random.randint(1, params['max_number'] // 2)
            self.target = num1 + num2
            self.operation_symbol = "+"
        
        elif self.operation == '-':
            num1 = random.randint(params['max_number'] // 2, params['max_number'])
            num2 = random.randint(1, num1)
            self.target = num1 - num2
            self.operation_symbol = "-"
        
        elif self.operation == '*':
            num1 = random.randint(2, min(12, params['max_number'] // 3))
            num2 = random.randint(2, min(12, params['max_number'] // 3))
            self.target = num1 * num2
            self.operation_symbol = "×"
        
        elif self.operation == '/':
            # Make sure division results in whole number
            num2 = random.randint(2, 12)
            self.target = random.randint(2, params['max_number'] // num2)
            num1 = self.target * num2
            self.operation_symbol = "÷"
        
        # Generate choices including the correct pair
        self.choices = [num1, num2]
        
        # Add wrong choices
        while len(self.choices) < params['num_choices']:
            wrong = random.randint(1, params['max_number'])
            if wrong not in self.choices:
                self.choices.append(wrong)
        
        random.shuffle(self.choices)
        
        # Reset selection
        self.selected_numbers = []
        self.selected_indices = []
        
        # Create rectangles for clickable numbers
        self.choice_rects = []
        num_cols = min(3, params['num_choices'])
        num_rows = (params['num_choices'] + num_cols - 1) // num_cols
        
        button_width = 120
        button_height = 80
        start_y = 300
        spacing_x = 150
        spacing_y = 120
        
        for i, choice in enumerate(self.choices):
            row = i // num_cols
            col = i % num_cols
            total_width = num_cols * spacing_x - 30
            start_x = (WINDOW_WIDTH - total_width) // 2
            
            x = start_x + col * spacing_x
            y = start_y + row * spacing_y
            rect = pygame.Rect(x, y, button_width, button_height)
            self.choice_rects.append((rect, choice))
    
    def apply_operation(self, num1, num2):
        """Apply the current operation to two numbers"""
        if self.operation == '+':
            return num1 + num2
        elif self.operation == '-':
            return num1 - num2
        elif self.operation == '*':
            return num1 * num2
        elif self.operation == '/':
            if num2 == 0:
                return None
            return num1 / num2 if num1 % num2 == 0 else None
        return None
    
    def check_answer(self):
        """Check if the selected numbers produce the target"""
        if len(self.selected_numbers) != 2:
            return
        
        num1, num2 = self.selected_numbers
        
        # Try both orders (for non-commutative operations)
        result1 = self.apply_operation(num1, num2)
        result2 = self.apply_operation(num2, num1)
        
        if result1 == self.target or result2 == self.target:
            self.score += 10
            self.level += 1
            self.feedback = "CORRECT! ✓"
            self.feedback_color = GREEN
            self.generate_problem()
        else:
            self.feedback = f"WRONG! Target was {self.target}"
            self.feedback_color = RED
            # Clear selection on wrong answer
            self.selected_numbers = []
            self.selected_indices = []
        
        self.feedback_timer = pygame.time.get_ticks()
    
    def get_time_remaining(self):
        """Calculate remaining time"""
        elapsed = (pygame.time.get_ticks() - self.start_time) / 1000
        remaining = max(0, self.time_limit - elapsed)
        return remaining
    
    def draw(self):
        """Draw the game screen"""
        self.screen.fill(WHITE)
        
        if self.game_over:
            self.draw_game_over()
            return
        
        # Draw timer
        time_remaining = self.get_time_remaining()
        minutes = int(time_remaining // 60)
        seconds = int(time_remaining % 60)
        time_text = f"Time: {minutes}:{seconds:02d}"
        time_surface = MEDIUM_FONT.render(time_text, True, BLACK)
        self.screen.blit(time_surface, (20, 20))
        
        # Draw score and level
        score_text = f"Score: {self.score}"
        score_surface = MEDIUM_FONT.render(score_text, True, BLACK)
        self.screen.blit(score_surface, (WINDOW_WIDTH - 200, 20))
        
        level_text = f"Level: {self.level}"
        level_surface = SMALL_FONT.render(level_text, True, BLACK)
        self.screen.blit(level_surface, (WINDOW_WIDTH - 200, 60))
        
        # Draw operation box (top left)
        operation_label = SMALL_FONT.render("Operator:", True, BLACK)
        self.screen.blit(operation_label, (150, 120))
        
        operation_box = pygame.Rect(150, 160, 100, 80)
        pygame.draw.rect(self.screen, LIGHT_GRAY, operation_box)
        pygame.draw.rect(self.screen, BLACK, operation_box, 3)
        
        operation_text = LARGE_FONT.render(self.operation_symbol, True, BLACK)
        text_rect = operation_text.get_rect(center=operation_box.center)
        self.screen.blit(operation_text, text_rect)
        
        # Draw target box (top right)
        target_label = SMALL_FONT.render("Target:", True, BLACK)
        self.screen.blit(target_label, (550, 120))
        
        target_box = pygame.Rect(550, 160, 100, 80)
        pygame.draw.rect(self.screen, LIGHT_GRAY, target_box)
        pygame.draw.rect(self.screen, BLACK, target_box, 3)
        
        target_text = LARGE_FONT.render(str(self.target), True, BLACK)
        text_rect = target_text.get_rect(center=target_box.center)
        self.screen.blit(target_text, text_rect)
        
        # Draw instruction
        instruction_text = SMALL_FONT.render("Select two numbers:", True, DARK_GRAY)
        self.screen.blit(instruction_text, (WINDOW_WIDTH // 2 - 120, 260))
        
        # Draw choices
        for i, (rect, choice) in enumerate(self.choice_rects):
            # Check if this choice is selected
            if i in self.selected_indices:
                pygame.draw.rect(self.screen, YELLOW, rect)
            # Check if mouse is hovering
            elif rect.collidepoint(pygame.mouse.get_pos()):
                pygame.draw.rect(self.screen, BLUE, rect)
            else:
                pygame.draw.rect(self.screen, LIGHT_GRAY, rect)
            
            pygame.draw.rect(self.screen, BLACK, rect, 3)
            
            choice_text = LARGE_FONT.render(str(choice), True, BLACK)
            text_rect = choice_text.get_rect(center=rect.center)
            self.screen.blit(choice_text, text_rect)
        
        # Draw feedback (if recent)
        current_time = pygame.time.get_ticks()
        if current_time - self.feedback_timer < 1500:  # Show for 1.5 seconds
            feedback_surface = TITLE_FONT.render(self.feedback, True, self.feedback_color)
            feedback_rect = feedback_surface.get_rect(center=(WINDOW_WIDTH // 2, 520))
            self.screen.blit(feedback_surface, feedback_rect)
    
    def draw_game_over(self):
        """Draw game over screen"""
        self.screen.fill(WHITE)
        
        # Game over title
        game_over_text = TITLE_FONT.render("TIME'S UP!", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = LARGE_FONT.render(f"Final Score: {self.score}", True, BLACK)
        score_rect = score_text.get_rect(center=(WINDOW_WIDTH // 2, 250))
        self.screen.blit(score_text, score_rect)
        
        # Final level
        level_text = MEDIUM_FONT.render(f"Reached Level: {self.level}", True, BLACK)
        level_rect = level_text.get_rect(center=(WINDOW_WIDTH // 2, 320))
        self.screen.blit(level_text, level_rect)
        
        # Restart instruction
        restart_text = SMALL_FONT.render("Press SPACE to play again or ESC to quit", True, DARK_GRAY)
        restart_rect = restart_text.get_rect(center=(WINDOW_WIDTH // 2, 450))
        self.screen.blit(restart_text, restart_rect)
    
    def handle_click(self, pos):
        """Handle mouse click on choices"""
        if self.game_over:
            return
        
        for i, (rect, choice) in enumerate(self.choice_rects):
            if rect.collidepoint(pos):
                # Toggle selection
                if i in self.selected_indices:
                    # Deselect
                    self.selected_indices.remove(i)
                    self.selected_numbers.remove(choice)
                elif len(self.selected_indices) < 2:
                    # Select
                    self.selected_indices.append(i)
                    self.selected_numbers.append(choice)
                    
                    # If two numbers are selected, check the answer
                    if len(self.selected_numbers) == 2:
                        self.check_answer()
                break
    
    def reset_game(self):
        """Reset the game to initial state"""
        self.score = 0
        self.level = 1
        self.start_time = pygame.time.get_ticks()
        self.feedback = ""
        self.feedback_timer = 0
        self.feedback_color = BLACK
        self.game_over = False
        self.selected_numbers = []
        self.selected_indices = []
        self.generate_problem()
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            self.clock.tick(FPS)
            
            # Check if time is up
            if self.get_time_remaining() <= 0 and not self.game_over:
                self.game_over = True
            
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if self.game_over:
                        if event.key == pygame.K_SPACE:
                            self.reset_game()
                        elif event.key == pygame.K_ESCAPE:
                            running = False
            
            # Draw everything
            self.draw()
            pygame.display.flip()
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = NumerosityGame()
    game.run()
