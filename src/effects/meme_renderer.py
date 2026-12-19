
import cv2


class MemeRenderer:
    """Renders transparent meme images over webcam frames."""

    @staticmethod
    def render(frame, effect_config):
        """Draw a meme overlay onto a frame."""

        image_path = effect_config["image"]

        meme = cv2.imread(
            str(image_path),
            cv2.IMREAD_UNCHANGED,
        )

        if meme is None:
            print(f"[WARNING] Unable to load meme: {image_path}")
            return frame

        # Convert images without alpha into BGRA.
        if len(meme.shape) == 2:
            meme = cv2.cvtColor(
                meme,
                cv2.COLOR_GRAY2BGRA,
            )
        elif meme.shape[2] == 3:
            meme = cv2.cvtColor(
                meme,
                cv2.COLOR_BGR2BGRA,
            )

        frame_height, frame_width = frame.shape[:2]

        meme_height, meme_width = meme.shape[:2]

        # Calculate new dimensions while preserving aspect ratio.
        target_width = int(
            frame_width * effect_config["width_ratio"]
        )

        scale = target_width / meme_width

        target_height = int(meme_height * scale)

        if target_height > frame_height:
            scale = frame_height / meme_height
            target_width = int(meme_width * scale)
            target_height = frame_height

        meme = cv2.resize(
            meme,
            (target_width, target_height),
            interpolation=cv2.INTER_AREA,
        )

        # Calculate overlay position.
        position = effect_config.get(
            "position",
            "top_center",
        )

        if position == "top_center":
            x = (frame_width - target_width) // 2
            y = 20

        elif position == "center":
            x = (frame_width - target_width) // 2
            y = (frame_height - target_height) // 2

        elif position == "bottom_center":
            x = (frame_width - target_width) // 2
            y = frame_height - target_height - 20

        else:
            x = 20
            y = 20

        # Clip overlay coordinates to the frame.
        x1 = max(0, x)
        y1 = max(0, y)

        x2 = min(frame_width, x + target_width)
        y2 = min(frame_height, y + target_height)

        if x1 >= x2 or y1 >= y2:
            return frame

        # Crop meme if it extends beyond the frame.
        meme_x1 = x1 - x
        meme_y1 = y1 - y
        meme_x2 = meme_x1 + (x2 - x1)
        meme_y2 = meme_y1 + (y2 - y1)

        overlay = meme[
            meme_y1:meme_y2,
            meme_x1:meme_x2,
        ]

        roi = frame[y1:y2, x1:x2]

        # Alpha blending.
        alpha = overlay[:, :, 3:4] / 255.0

        foreground = overlay[:, :, :3]

        blended = (
            foreground * alpha
            + roi * (1.0 - alpha)
        )

        frame[y1:y2, x1:x2] = blended.astype("uint8")

        return frame
