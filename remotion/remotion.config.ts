/**
 * Note: When using the Node.JS APIs, the config file
 * doesn't apply. Instead, pass options directly to the APIs.
 *
 * All configuration options: https://remotion.dev/docs/config
 */

import { Config } from "@remotion/cli/config";

Config.setRspack(true);
Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
Config.setDefaultPremountInSeconds(2);
// GPU drawing through ANGLE: 2-2.8x faster on the GTX 1650, same image (PSNR 44-48 dB vs CPU, 2026-12-11).
Config.setChromiumOpenGlRenderer("angle");
