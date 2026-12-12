from src.castles import iter_castles, release, get_castle_name_by_avatar, get_castle
from src.logger import logger, setup_logger, log_summary
from src.utils import parse_instance, start_game
from src.device import launch_instance
from src.screen import check_avatar


def main():
    instance = parse_instance()
    launch_instance(instance)
    setup_logger(instance)
    try:
        _run()
    finally:
        log_summary()


def _run():
    castles = iter_castles()
    castle = None
    try:
        castle = next(castles, None)
        if castle is None:
            return
        start_game()
        castle.load()
        avatar = check_avatar()
        if avatar is None:
            assert castle.account is None, f"Loaded into start screen, but every castle is bound."
            castle.new_account()
        else:
            name = get_castle_name_by_avatar(avatar)
            assert name is not None
            logger.info(f"Currently logged into {name}")
            if castle.name != name:
                account = get_castle(name)['account']
                castle.log_into_account(account)

    except:
        logger.exception("Exception occurred while logging into first castle.")
        if castle is not None:
            release(castle.name)
        raise

    while True:
        assert castle is not None
        old_name = None
        new_name = None
        try:
            old_name = castle.name
            castle.grow()
            old_account = castle.account
            assert old_account is not None
            castle = next(castles, None)
            if castle is None:
                break
            new_name = castle.name
            if new_name != old_name:
                castle.log_into_account(old_account)
        except:
            if new_name is not None:
                release(new_name)
            logger.exception("Exception occurred in main loop.")
            raise

        finally:
            assert old_name is not None
            release(old_name)




if __name__ == "__main__":
    main()
