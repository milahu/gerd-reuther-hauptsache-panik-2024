#!/bin/sh

# TODO set config values
cover_src=060-rotate-crop/159.jpg

magick "$cover_src" -scale 50% -quality 50% cover.avif
